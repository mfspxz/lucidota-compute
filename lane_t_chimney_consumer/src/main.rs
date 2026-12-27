//! Night lane T wired consumer: chimney-etl rows 195-197.
//! 195 staged pipeline = etl-parse run_parse -> etl-extract
//! run_extract over custodied SourceDocs (host from
//! organelle-core-adapter, deterministic caller timestamps).
//! 196 etl-exchange = TokenBucket + FallbackPlan + LaneBudget
//! (state files under the caller dir; no provider call).
//! 197 etl-retrieve = hybrid retrieve() over a caller DB
//! (FTS + vec RRF; query vector from argv, never a provider).
//! JSON on stdout; exit 2 unknown subcommand, exit 1 owner error.

use serde_json::{json, Value};
use std::path::{Path, PathBuf};

fn pipeline(run_dir: &Path, variant: &str) -> Result<Value, String> {
    use etl_extract::{run_extract, ExtractConfig};
    use etl_parse::{run_parse, ParseConfig};
    use organelle_contracts::SourceDoc;
    std::fs::create_dir_all(run_dir).map_err(|e| e.to_string())?;
    let src = run_dir.join("sources");
    std::fs::create_dir_all(&src).map_err(|e| e.to_string())?;
    let docs_text: Vec<(&str, Vec<u8>)> = match variant {
        "good" => vec![
            ("hello.md", b"# Hello\nZack owns a trike and rides it through the city every day.\nSecond paragraph with more words to make the chunk substantial.".to_vec()),
            ("world.md", b"# World\nThe chimney pipeline stages documents into a graph.\nEntities and triples are extracted deterministically.".to_vec()),
        ],
        "mutated" => vec![
            ("hello.md", b"# Hello\nZack owns a cargo bike and rides it through the city every day.\nSecond paragraph with more words to make the chunk substantial.".to_vec()),
        ],
        "oversize" => {
            let mut big = b"# Big\n".to_vec();
            big.resize(2 * 1024 * 1024 + 1, b'x');
            vec![("big.md", big)]
        }
        "empty" => vec![],
        other => return Err(format!("unknown variant {other}")),
    };
    let mut docs = Vec::new();
    for (name, bytes) in &docs_text {
        let path = src.join(name);
        std::fs::write(&path, bytes).map_err(|e| e.to_string())?;
        docs.push(SourceDoc {
            source_id: etl_parse::mappers::sha256_hex(name.as_bytes()),
            uri: format!("file://{}", path.display()),
            content_hash: etl_parse::mappers::sha256_hex(bytes),
            landed_path: path.to_string_lossy().to_string(),
            discovered_at: 1_763_000_000,
        });
    }
    let host = organelle_core_adapter::build_host(run_dir).map_err(|e| format!("{e:?}"))?;
    let ctx = organelle_core_adapter::flow_context();
    let parse = run_parse(
        &host,
        &ParseConfig { run_dir: run_dir.to_path_buf(), run_id: "lane-t".into(), parsed_at: 1_763_000_000 },
        &ctx,
        &docs,
    ).map_err(|e| format!("{e:?}"))?;
    let chunks: Vec<_> = parse.outcomes.iter().flat_map(|o| o.chunks.clone()).collect();
    let chunk_ids: Vec<String> = chunks.iter().map(|c| c.chunk_id.clone()).collect();
    let extract = run_extract(
        &host,
        &ExtractConfig { run_dir: run_dir.to_path_buf(), run_id: "lane-t".into(), extracted_at: 1_763_000_000, split_entity_ids: vec![] },
        &ctx,
        &chunks,
    ).map_err(|e| format!("{e:?}"))?;
    Ok(json!({
        "row": 195, "variant": variant,
        "docs_in": parse.docs_in,
        "outcomes": parse.outcomes.len(),
        "quarantined_docs": parse.quarantined_docs.len(),
        "quarantine_reasons": parse.quarantined_docs.iter().map(|q| q.reason.clone()).collect::<Vec<_>>(),
        "chunks": chunks.len(),
        "chunk_ids_hash": etl_parse::mappers::sha256_hex(chunk_ids.join(",").as_bytes()),
        "parse_accounting": parse.accounting_holds(),
        "parse_receipt_verify": parse.receipt.verify(),
        "extractions": extract.extractions.len(),
        "entities": extract.entities.len(),
        "triples": extract.triples.len(),
        "quarantined_triples": extract.quarantined_triples.len(),
        "extract_accounting": extract.accounting_holds(),
        "extract_receipt_verify": extract.receipt.verify(),
    }))
}

fn exchange(state_dir: &Path) -> Result<Value, String> {
    use etl_exchange::bucket::TokenBucket;
    use etl_exchange::plan::{BudgetCategory, FallbackPlan, LaneBudget};
    std::fs::create_dir_all(state_dir).map_err(|e| e.to_string())?;
    let bucket = TokenBucket::new(state_dir.join("bucket.json"), 2);
    let a1 = bucket.acquire(1.0, 1000.0).map_err(|e| format!("{e:?}"))?;
    let a2 = bucket.acquire(1.0, 1000.0).map_err(|e| format!("{e:?}"))?;
    let a3 = bucket.acquire(1.0, 1000.0).map_err(|e| format!("{e:?}"))?;
    let peek = bucket.peek(1000.0);
    let plan = FallbackPlan::default_embed_plan(state_dir, 100);
    let first = plan.acquire(1000.0).map(|(p, _)| p.as_str().to_string());
    let mut rpm_after_429 = None;
    if let Some((provider, _)) = plan.acquire(1000.0) {
        rpm_after_429 = plan.record_429(provider, 1000.0).ok().map(|v| v.rpm_limit);
    }
    let after_429 = plan.acquire(1000.0).map(|(p, _)| p.as_str().to_string());
    let mut budget = LaneBudget::load(&state_dir.join("lane-budget.json"), 10);
    // check() fails closed on a missing state file; seed by
    // recording the first call, then gate subsequent calls.
    let budget_check_before = budget.check(BudgetCategory::NormalOperations);
    let mut recorded = 0;
    if budget.record_call().is_ok() { recorded += 1; }
    while budget.check(BudgetCategory::NormalOperations) && recorded < 20 {
        if budget.record_call().is_err() { break; }
        recorded += 1;
    }
    Ok(json!({
        "row": 196,
        "acquire": [a1.0, a2.0, a3.0],
        "tokens_available": peek.tokens_available,
        "retry_after_s": a3.1.retry_after_s,
        "plan_first": first,
        "rpm_after_429": rpm_after_429,
        "plan_after_429": after_429,
        "budget_check_before": budget_check_before,
        "budget_recorded": recorded,
        "budget_check_after": budget.check(BudgetCategory::NormalOperations),
        "budget_utilization": budget.utilization(),
    }))
}

#[cfg(feature = "retrieve")]
fn retrieve(db: &Path, query: &str, vector: Option<Vec<f32>>, rebuild: bool) -> Result<Value, String> {
    use etl_retrieve::search::{retrieve, RetrieveOptions};
    let opts = RetrieveOptions {
        query: query.to_string(), query_vector: vector, limit: 10, candidates: 50,
        model: None, config: None, rebuild, force_fallback: false,
    };
    let result = retrieve(db, &opts).map_err(|e| format!("{e:?}"))?;
    Ok(json!({
        "row": 197,
        "result_ids": result.results.iter().map(|h| h.chunk_id.clone()).collect::<Vec<_>>(),
        "sources": result.results.iter().map(|h| h.sources.clone()).collect::<Vec<_>>(),
        "fts_hits": result.meta.fts_hits,
        "vec_hits": result.meta.vec_hits,
        "vec_via": serde_json::to_value(result.meta.vec_via).unwrap_or(Value::Null),
        "rebuilt": result.meta.rebuilt,
        "vec_version": result.meta.vec_version,
        "rrf_k": result.meta.rrf_k,
    }))
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let out = match args.get(1).map(|s| s.as_str()) {
        Some("pipeline") => pipeline(
            &PathBuf::from(args.get(2).cloned().unwrap_or_default()),
            args.get(3).map(|s| s.as_str()).unwrap_or("good")),
        Some("exchange") => exchange(&PathBuf::from(args.get(2).cloned().unwrap_or_default())),
        #[cfg(feature = "retrieve")]
        Some("retrieve") => {
            let db = PathBuf::from(args.get(2).cloned().unwrap_or_default());
            let query = args.get(3).cloned().unwrap_or_default();
            let vector = match args.get(4).map(|s| s.as_str()) {
                Some("-") | None => None,
                Some(v) => serde_json::from_str::<Vec<f32>>(v).ok(),
            };
            let rebuild = args.get(5).map(|s| s == "rebuild").unwrap_or(false);
            retrieve(&db, &query, vector, rebuild)
        }
        other => { eprintln!("unknown subcommand {other:?}"); std::process::exit(2); }
    };
    match out {
        Ok(v) => println!("{}", serde_json::to_string(&v).unwrap()),
        Err(e) => { eprintln!("{e}"); std::process::exit(1); }
    }
}

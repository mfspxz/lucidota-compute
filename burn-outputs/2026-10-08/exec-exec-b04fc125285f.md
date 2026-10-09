# Burn execution exec-b04fc125285f

- ts: 2026-10-08T21:19:21Z
- lane: nvidia
- task_id: task-572f2cc160fe
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eed542a7056794fb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16500
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b04fc125285f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b04fc125285f.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_empty() {
        assert_eq!(sha_hex(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    }

    #[test]
    fn test_simple_ascii() {
        assert_eq!(sha_hex("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    }

    #[test]
    fn test_unicode() {
        let s = "😀";
        let hash = sha_hex(s);
        assert_eq!(hash.len(), 64);
        assert_eq!(hash, sha_hex(s));
    }

    #[test]
    fn test_long_input() {
        let s = vec!['a'; 1_000_000].into_iter().collect::<String>();
        let hash = sha_hex(&s);
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_adversarial_large_allocation() {
        let s = std::iter::repeat('x').take(10_000_000).collect::<String>();
        let hash = sha_hex(&s);
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_deterministic() {
        let s = "deterministic test";
        let h1 = sha_hex(s);
        let h2 = sha_hex(s);
        assert_eq!(h1, h2);
    }
}

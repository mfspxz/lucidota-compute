# Burn execution exec-b18930f6ea14

- ts: 2026-10-08T20:56:40Z
- lane: nvidia
- task_id: task-35000f9fbbb2
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for pl_state in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e79637f928767a53
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24107
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b18930f6ea14"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b18930f6ea14.txt

## Output excerpt

#[cfg(test)]
mod tests_pl_state {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::process::Command;

    fn mock_bin<F>(mut maker: F) -> std::path::PathBuf
    where
        F: FnMut() -> String,
    {
        let dir = env::temp_dir();
        let path = dir.join(format!("mock_pl_{}", std::process::id()));
        let script = format!(
            r#"#!/usr/bin/env sh
printf '%s' "$(cat)"
"#,
        );
        let mut f = fs::File::create(&path).expect("create mock binary");
        f.write_all(script.as_bytes())
            .expect("write mock binary");
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mut perms = f.metadata().expect("metadata").permissions();
            perms.set_mode(0o755);
            f.set_permissions(perms).expect("set executable");
        }
        // We'll replace the script's stdin with the desired output via a wrapper:
        // Instead of trying to modify the script, we create a second script that
        // echoes the fixed output and call that as the binary.
        let out = maker();
        let wrapper_path = dir.join(format!("mock_pl_wrapper_{}", std::process::id()));
        let wrapper = format!(
            r#"#!/usr/bin/env sh
printf '%s' '{}'
"#,
            out.replace("'", r#"'\''"#)
        );
        let mut wf = fs::File::create(&wrapper_path)
            .expect("create wrapper");
        wf.write_all(wrapper.as_bytes())
            .expect("write wrapper");
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mut perms = wf.metadata().expect("metadata").permissions();
            perms.set_mode(0o755);
            wf.set_permissions(perms).expect("set executable");
        }
        wrapper_path
    }

    #[test]
    fn happy_path_parses_json() {
        let json = r#"[{"claim_id":"c1","implemented":"yes","deployed":"no","proven":"partial","overall":"ok"}]"#;
        let bin = mock_bin(|| json.to_string());
        env::set_var("PL_BIN", bin.to_str().unwrap());
        let res = pl_state();
        env::remove_var("PL_BIN");
        let expected = Some(vec![{
            let mut m = BTreeMap::new();
            m.insert("claim_id".to_string(), "c1".to_string());
            m

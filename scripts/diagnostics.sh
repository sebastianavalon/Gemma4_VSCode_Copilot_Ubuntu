#!/usr/bin/env bash
# Read-only; no sudo, no downloads, localhost API only.
set -u
export LC_ALL=C
section(){ printf '\n===== %s =====\n' "$1"; }
have(){ command -v "$1" >/dev/null 2>&1; }
run(){ printf '+ '; printf '%q ' "$@"; printf '\n'; if have timeout; then timeout 12s "$@" 2>&1 || printf '[unavailable/nonzero/timeout]\n'; else "$@" 2>&1 || printf '[unavailable/nonzero]\n'; fi; }
section "OS and environment"
if [[ -r /etc/os-release ]]; then grep -E '^(NAME|VERSION|VERSION_ID|ID)=' /etc/os-release; fi
run uname -m
run uname -r
if grep -qiE 'microsoft|wsl' /proc/sys/kernel/osrelease 2>/dev/null || [[ -n "${WSL_DISTRO_NAME:-}" ]]; then
  printf 'Detected WSL; distribution: %s\n' "${WSL_DISTRO_NAME:-unknown}"
else printf 'No WSL marker detected. Verify native vs container/SSH.\n'; fi
[[ -f /.dockerenv || -f /run/.containerenv ]] && printf 'Container marker present.\n'
[[ -n "${SSH_CONNECTION:-}" ]] && printf 'SSH marker present.\n'
run ps -p 1 -o comm=
section "CPU / RAM / swap"
have lscpu && lscpu | grep -E '^(Architecture|CPU\(s\)|On-line CPU\(s\) list|Model name|Thread\(s\) per core|Core\(s\) per socket|Socket\(s\)):' || true
run nproc
if have free; then run free -h; fi
if have swapon; then run swapon --show; fi
section "Disk"
run df -hP . / /home /var /usr/share
if [[ -d /usr/share/ollama/.ollama/models ]]; then run df -hP /usr/share/ollama/.ollama/models; fi
if [[ -d "$HOME/.ollama/models" ]]; then run df -hP "$HOME/.ollama/models"; fi
printf 'Nondefault model storage: inspect actual location separately without revealing secrets.\n'
section "NVIDIA"
if have nvidia-smi; then
 run nvidia-smi --query-gpu=name,driver_version,memory.total,memory.used,memory.free,utilization.gpu --format=csv
elif [[ -x /usr/lib/wsl/lib/nvidia-smi ]]; then
 run /usr/lib/wsl/lib/nvidia-smi --query-gpu=name,driver_version,memory.total,memory.used,memory.free,utilization.gpu --format=csv
else printf 'nvidia-smi unavailable; do NOT install driver without resolving host type.\n'; fi
if have lspci; then lspci | grep -Ei 'NVIDIA|VGA compatible controller|3D controller' || true; fi
if have nvcc; then run nvcc --version; else printf 'nvcc absent (not by itself a blocker for Ollama).\n'; fi
section "Tools and VS Code"
for cmd in curl python3 git zstd ollama code code-insiders; do
 if have "$cmd"; then printf '%s: found\n' "$cmd"; else printf '%s: missing\n' "$cmd"; fi
done
if have code; then
 run code --version
 if have timeout; then timeout 15s code --list-extensions --show-versions 2>/dev/null | grep -Ei '^(github\.copilot|ollama\.|ms-vscode-remote\.remote-wsl|continue\.|saoudrizwan\.claude-dev)' || true; fi
 printf 'Check UI and extension host placement separately.\n'
fi
section "Ollama service and port"
if have systemctl; then
 run systemctl show ollama.service -p LoadState -p ActiveState -p SubState -p UnitFileState -p FragmentPath -p DropInPaths -p User
fi
if have ss; then ss -ltn 'sport = :11434' 2>&1 || true; fi
if have ollama; then
 run ollama --version
 # Force the CLI to the local endpoint regardless of shell environment.
 run env OLLAMA_HOST=127.0.0.1:11434 ollama list
 run env OLLAMA_HOST=127.0.0.1:11434 ollama ps
fi
if have curl; then
 run curl --noproxy '*' --max-time 3 --fail --silent --show-error http://127.0.0.1:11434/api/version
 printf '\n'
fi
section "Next checks"
printf '%s\n' 'Verify exact VS Code session/harness (local/WSL/SSH), Copilot policy and chosen model in UI.' 'Check free VRAM before any benchmark. No modifications or installations performed.'

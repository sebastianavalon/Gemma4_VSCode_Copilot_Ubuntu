# Źródła oficjalne, zweryfikowane 23.12.2026
Dokumentacja i nazwy funkcji mogą ulec zmianie. Agent ma ponownie sprawdzić aktualną wersję na komputerze docelowym, zwłaszcza eksperymentalne BYOK.

## Gemma 4 i sprzęt
- https://gemma.ai/models/gemma-4/ — warianty i pamięć; deklaracje wymagań są zależne od runtime.
- https://gemma.ai/deployment/ollama/ — przykłady uruchomienia i kontekst.
- https://ollama.com/library/gemma4/tags — rzeczywiste nazwy tagów i rozmiary (12B Q4_K_M 8 GB; 26B A4B Q4_K_M 18 GB; E4B Q4_K_M 6,6 GB; 31B Q4_K_M 20 GB; 12B Q8_0 13 GB).
- https://www.nvidia.com/pl-pl/geforce/graphics-cards/50-series/rtx-5070-family/ — RTX 5070 Ti: 16 GB GDDR7.
- https://docs.ollama.com/gpu — obsługa RTX 50xx, Blackwell; sprawdź bieżący sterownik dla konkretnej karty.
- https://docs.nvidia.com/cuda/wsl-user-guide/ — CUDA w WSL korzysta ze sterownika Windows.
- https://learn.microsoft.com/en-us/windows/wsl/wsl-config — przykładowe limity WSL2; nie dotyczy natywnego Ubuntu.

## Ollama
- https://docs.ollama.com/linux — oficjalny instalator, serwis systemd i konfiguracja.
- https://docs.ollama.com/faq — flash attention, KV cache, parametry środowiskowe, lokalne wyłączenie chmury.
- https://docs.ollama.com/context-length — 64K zalecane dla agentów, sprawdzenie rzeczywistego rozmiaru przez ollama ps.
- https://docs.ollama.com/api/generate — metryki czasowe API i opcje generowania.
- https://docs.ollama.com/api/chat — tool calls i rozmowy.
- https://docs.ollama.com/troubleshooting — logi i diagnostyka.
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md — opcjonalne zaawansowane sterowanie hybrydą MoE i serwerem.

## VS Code i Copilot
- https://marketplace.visualstudio.com/items?itemName=ollama.ollama — oficjalne rozszerzenie; obecne minimum VS Code 1.127.
- https://github.com/ollama/ollama-vscode — wymagania, wykrywanie loopback i diagnostyka.
- https://github.com/ollama/ollama/blob/main/docs/integrations/vscode.mdx — dopasowanie kontekstu i kroki integracji.
- https://code.visualstudio.com/docs/agent-customization/model-providers — aktualne BYOK, Copilot harness i ograniczenia lokalnych endpointów w zdalnym Agent Host; Local harness ma zostać wycofany w lutym 2027.
- https://code.visualstudio.com/docs/agents/reference/ai-settings — eksperymentalne chat.agentHost.byokModels.enabled, zakres directEndpoints, aktualne nazwy opcji.
- https://code.visualstudio.com/docs/agents/concepts/language-models — rozróżnienie modelu, agenta i usług chmurowych.
- https://code.visualstudio.com/docs/agent-customization/custom-instructions — automatyczne .github/copilot-instructions.md.
- https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference — reguły wykrywania instrukcji.
- https://code.visualstudio.com/docs/remote/wsl — praca VS Code w WSL.

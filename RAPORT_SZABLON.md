# Raport wdrożenia (utwórz kopię RAPORT_WDROZENIA.md)
Data:
Tryb: Ubuntu native / WSL2 / inny:
Wersje: Ubuntu / kernel / VS Code / Copilot / Ollama extension / Ollama:
CPU (model, logiczne wątki dostępne), RAM całkowity/dostępny:
GPU / sterownik / VRAM całkowita i wolna:
Dysk i położenie modeli:
Czy nvidia-smi działa? Czy 11434 jest wyłącznie loopback?:
Czy model lokalny jest widoczny w Copilot Agent (nie tylko w Chat)?:
Status: PASS / WARN / FAIL / NIE DOTYCZY (dla każdego etapu)
Zgody uzyskane, wykonane zmiany i ścieżki kopii zapasowych:
## Benchmark
| tag i digest | kwantyzacja | kontekst żądany/rzeczywisty | tryb think | GPU% / CPU% | wolna VRAM / RAM | cold/warm | tok/s prompt | tok/s generowanie | czas | jakość / uwagi |
|---|---|---|---|---|---|---|---|---|---|---|
## Testy
- API version/list/model info:
- Generowanie:
- Tool call API (syntetyczna funkcja):
- Agent w UI: model/harness/host:
- Odczyt fixture, stworzenie skryptu, uruchomienie, wynik:
- Brak cichego fallbacku do chmury (co i jak potwierdzono; czego nie można potwierdzić):
- Błąd negatywny:
- Czy istniejące pipeline'y są niezmienione?:
## Wycofanie
Konkretne polecenia i zmienione pliki (bez wrażliwych danych):
## Zalecenia
Model codzienny / model złożony / zalecany kontekst:
Blokery i pozostałe decyzje:

# Gemma 4 + VS Code / GitHub Copilot Agent — pakiet wdrożeniowy
Wersja 1.0 | 23.12.2026 | dla Ubuntu (natywnego lub WSL2)

## Cel
Uruchomić lokalny model Gemma 4 na komputerze użytkownika i zintegrować go z czatem/agentem VS Code, jeśli pozwala na to konkretna wersja i tryb sesji. Sprzęt docelowy może być słabszy od komputera źródłowego: nie zakładaj typu GPU ani wielkości pamięci. Priorytet: stabilność środowiska, brak niepowiązanych zmian i kontrola danych.

Pakiet NIE zawiera wag modeli, instalatorów binarnych, kluczy API ani sterowników. Modele będą pobierane na docelowym komputerze w uzgodnionych etapach. Żaden skrypt nie instaluje systemowego oprogramowania automatycznie.

## Szybki start
1. Rozpakuj ZIP na docelowym komputerze (np. do katalogu Pulpit).
2. W VS Code wybierz **File → Open Folder** i otwórz katalog `Gemma4_VSCode_Copilot_Ubuntu` (nie pojedynczy plik). W WSL otwórz go w oknie połączonym z właściwą dystrybucją.
3. Upewnij się, że terminal VS Code działa w Ubuntu, nie PowerShellu ani w zdalnym kontenerze.
4. Otwórz GitHub Copilot Chat → Agent i wklej zawartość `PROMPT_DLA_COPILOT.md`. Nie włączaj globalnego Auto Approve. Jeśli pakiet znajduje się w osobnym katalogu, nie otwieraj od razu projektu z danymi naukowymi.
5. Agent ma zacząć od diagnostyki, przedstawić wynik i plan zmian; dopiero potem przystępować do wdrożenia. Etapy z sudo, pobraniem oraz restartem usługi potwierdź zgodnie z instrukcją.
6. Po wdrożeniu agent ma udokumentować testy w `RAPORT_WDROZENIA.md` i wyraźnie wskazać, czy Gemma jest faktycznie wybrana w Copilot Agent, czy jedynie działa w czacie/API.

Jeżeli chcesz wykonać samą diagnostykę bez agenta:
```bash
bash scripts/diagnostics.sh | tee diagnostyka.txt
```
Zawartość raportu przejrzyj przed udostępnieniem. Skrypt nie używa sudo, nie pobiera plików i nie zmienia konfiguracji; sprawdza jedynie lokalny API na 127.0.0.1.

## Zawartość
- `.github/copilot-instructions.md` — automatyczne wskazówki dla Copilot w otwartym katalogu.
- `PROMPT_DLA_COPILOT.md` — zlecenie do wklejenia w Agent.
- `PLAN_WDROZENIA.md` — warunki, kolejność instalacji, warianty systemu, optymalizacja, testy, diagnostyka awarii, wycofanie zmian.
- `config/` — WYŁĄCZNIE przykładowe ustawienia, nie aktywują się same.
- `scripts/diagnostics.sh` — odczyt stanu środowiska.
- `scripts/test_local_model.py` — lokalny benchmark i opcjonalny test tool calling; tylko zainstalowany model, bez chmury i automatycznych pobrań.
- `sandbox-test/` — niewielkie fikcyjne dane do sprawdzenia odczytu pliku, edycji i terminala przez agenta.
- `RAPORT_SZABLON.md` — szablon dokumentacji wdrożenia.
- `RAPORT_WDROZENIA.md` — fakty i ograniczenia instalacji źródłowej.
- `DOBOR_MODELU.md` — diagnostyka słabszego sprzętu i wybór wariantu.
- `ZRODLA.md` — dokumentacje do ponownej weryfikacji na docelowym systemie.

## Założenia i ograniczenia
Parametry sprzętu docelowego nie są znane. Najpierw dokonaj diagnostyki z `DOBOR_MODELU.md`: 12B Q4_K_M (~8 GB pobrania) jest pierwszym kandydatem, a mniejsze E4B (~6,6 GB) i E2B (~4,6 GB) to alternatywy do uzgodnienia, jeżeli 12B jest nieodpowiedni. Przed każdym pobraniem uzgodnij dokładny tag. Nie pobieraj 26B bez osobnej zgody. Rzeczywiste użycie pamięci zależy także od kontekstu i klienta, a rozmiar pobrania nie jest minimalnym wymaganiem VRAM. Kontekst zwiększaj stopniowo tylko po pomiarach. Nie gwarantujemy 100% GPU ani integracji z każdym wydaniem VS Code.

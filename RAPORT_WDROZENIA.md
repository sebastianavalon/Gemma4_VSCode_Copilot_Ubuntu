# Raport wdrożenia źródłowego: Gemma 4 i VS Code

Data: 23.12.2026. Jest to raport z pierwszego komputera, **nie wynik diagnostyki komputera docelowego**.

## Fakty i decyzje

| Element | Stan |
|---|---|
| System | Ubuntu 26.04.1 LTS w WSL2, kernel 6.18.58.1 |
| Zasoby | Intel Core Ultra 7 265KF, 20 dostępnych wątków, 62 GiB RAM, 16 GiB swap |
| GPU | NVIDIA RTX 5070 Ti, około 16 GB VRAM, sterownik 610.88 |
| Runtime | Ollama 0.40.25 w WSL; instalacja w katalogu użytkownika |
| Model | `gemma4:12b-it-q4_K_M`, około 8,0 GB; identyfikator zaczynał się od `6114515d63c1` |
| VS Code | Raport początkowy: 1.149.0 na Windows; późniejszy serwer WSL: 1.151.1 |
| Provider | Oficjalne rozszerzenie `Ollama.ollama` 0.0.14; następnie zainstalowane również w WSL |

Użyto usługi systemd użytkownika `ollama-gemma4.service`. Konfiguracja zawierała `OLLAMA_HOST=127.0.0.1:11434` oraz `OLLAMA_NO_CLOUD=1`. Serwer nie był wystawiony publicznie. W ustawieniach użytkownika VS Code wprowadzono:

```json
{
  "chat.agentHost.byokModels.enabled": true,
  "chat.editor.localAgent.enabled": true,
  "chat.defaultToCopilotHarness": false,
  "chat.editor.preferCopilotHarness": false
}
```

Nie nadpisuj tym przykładem cudzych ustawień. `chat.agentHost.byokModels.enabled` nie usuwa ograniczenia lokalnego endpointu w zdalnym Copilot Agent Host; Local harness ma oddzielną ścieżkę i zależy od wersji oraz polityki. Zapowiedziano wycofanie Local harness w lutym 2027.

## Wyniki

- **PASS — API:** Ollama wykrywała model, generowała odpowiedzi i wykonywała syntetyczny test tool calling przez API.
- **PASS — GPU:** Ollama raportowała `100% GPU` przy żądanym kontekście 8192, 16384, 32768 i 64000. Po teście 64K chwilowo odnotowano 10 720 MiB zajętej i 5 276 MiB wolnej pamięci GPU.
- **WARN — kontekst:** testy 8K–64K używały krótkiego syntetycznego promptu (`think=false`) i nie wypełniały okna kontekstu. Nie dowodzą wydajności dla rzeczywistych długich zadań. Kontekst ustawiano dla pojedynczych żądań, nie jako domyślną konfigurację VS Code.
- **PASS — wykrywanie:** log rozszerzenia w WSL potwierdzał udostępnienie jednego modelu z `http://127.0.0.1:11434`.
- **WARN — sesja Copilot w WSL:** model nie był dostępny w selektorze zdalnej sesji Copilot; pojawiło się ostrzeżenie o braku BYOK. To ograniczenie hosta sesji, nie dowód uszkodzenia modelu. Nie zastosowano publicznego endpointu.
- **CZĘŚCIOWO — interfejs:** użytkownik odnalazł menu różdżki obok napisu **Copilot**. Z samej tej informacji nie wynika jeszcze, czy Gemma została wybrana i odpowiedziała w sesji Local.
- **NIEZWERYFIKOWANE — agent:** brak dowodu, że Gemma w VS Code rzeczywiście wykonała odczyt, edycję i terminal na syntetycznej fixturze. API tool calling nie jest takim dowodem.
- **NIE DOTYCZY:** 26B nie został pobrany ani przetestowany; nie modyfikowano sterownika NVIDIA.

Pierwsze i drugie pomiary czasu odpowiedzi dla 8192, 16384, 32768 i 64000 wynosiły odpowiednio 77,059/2,218 s, 7,309/2,390 s, 7,222/2,099 s oraz 7,804/1,927 s. Pierwsze uruchomienie obejmowało ładowanie; pomiary nie są obietnicą wydajności na innym sprzęcie.

## Powtórzenie integracji

1. W oknie VS Code połączonym z właściwym WSL zainstaluj oficjalne rozszerzenie Ollama w tym hoście i sprawdź `Ollama: Refresh Models` / `Ollama: Diagnose Models`.
2. W nowym czacie otwórz menu mechanizmu (na tym komputerze: różdżka obok **Copilot**) i wybierz **Local** jako harness. Etykieta Local określająca miejsce działania nie oznacza automatycznie tego harnessu.
3. Osobno wybierz `gemma4:12b-it-q4_K_M` w selektorze modeli Ollama. Jeśli Local lub model nie są dostępne, zgłoś wersję, politykę i wynik diagnostyki — nie obchodź ograniczenia przez udostępnianie API publicznie.
4. Wyślij syntetyczną prośbę, sprawdź nazwę modelu oraz `ollama ps` podczas żądania. Następnie wykonaj test agenta opisany w `PLAN_WDROZENIA.md` wyłącznie w `sandbox-test/`; zapisz rzeczywiste narzędzia i wyniki.

Lokalna inferencja nie gwarantuje, że inne funkcje VS Code lub Copilot działają offline. Nie wysyłaj danych poufnych w testach, sprawdź routing i wyłącz niepożądane narzędzia sieciowe.

## Wycofanie

Przed zmianami upewnij się, że nie trwają zapytania. Po osobnej zgodzie można zatrzymać i wyłączyć wyłącznie utworzoną usługę użytkownika `ollama-gemma4.service`, a w VS Code przywrócić poprzednie wartości tylko zmienionych ustawień. Nie usuwaj modelu, runtime ani rozszerzeń bez oddzielnej zgody i sprawdzenia, czy nie są używane gdzie indziej.

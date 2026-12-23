# Plan wdrożenia lokalnego Gemma 4 i GitHub Copilot Agent

## 0. Zasady i architektura
Ścieżka docelowa: VS Code (interfejs i koordynacja narzędzi) → oficjalne rozszerzenie Ollama (dostawca modelu) → serwer Ollama na 127.0.0.1:11434 → Gemma 4 na GPU lub GPU/CPU/RAM. Najpierw zmierz zasoby docelowego komputera i porównaj warianty według `DOBOR_MODELU.md`; 12B jest pierwszym kandydatem, 26B wyłącznie opcjonalnym eksperymentem po osobnej zgodzie. To nie jest trening modelu. RAM i VRAM nie sumują się w jedną równie szybką pamięć.

Copilot może używać usług chmurowych do funkcji pomocniczych, logowania, wyszukiwania, embeddingów, inline completions itd. Lokalna inferencja nie dowodzi pełnej pracy offline. Nie używaj poufnych sekwencji, danych z laboratoriów, artykułów, grantów ani loginów jako testu. Użyj danych fikcyjnych z pakietu. Jeśli cały przepływ ma być offline, wymaga to dodatkowej weryfikacji narzędzi lub osobno zatwierdzonego niezależnego agenta; nie obiecuj tego dla Copilot.

Instalacja warunkowa (nie wykonuj bloków hurtem). Przed modyfikacją systemu pokaż użytkownikowi zakres, integralność istniejących środowisk, przewidywane pobrania i cofnięcie zmian. Zachowuj istniejącą konfigurację bez nadpisywania. Za zgodą użytkownika wykonuj kolejno małe operacje, po każdej weryfikuj wynik. Nie wykonuj automatycznych prób naprawy przez reinstalację. Skrypt diagnostyczny i benchmark są narzędziami pomocniczymi, nie instalatorami.

## 1. Inwentaryzacja — bez zmian w systemie
W otwartym pakiecie:
```bash
bash scripts/diagnostics.sh | tee diagnostyka.txt
```
Zapisz:
- host systemu i środowisko terminala (native Ubuntu, WSL2, SSH, kontener), architekturę x86_64, wersję Ubuntu i kernel, PID 1; ewentualnie wykryj WSL z /proc/sys/kernel/osrelease.
- model procesora, wątki logiczne i fizyczne, rzeczywiste limity nproc/free; dostępna RAM i swap; typ i prędkość RAM jeśli bez odczytu wrażliwych danych można je potwierdzić. Nie wymagaj dmidecode/sudo.
- rzeczywisty model i dostępność GPU, wersję sterownika oraz VRAM wolną przed testem. Nie zakładaj konkretnej karty ani tego, że cała VRAM jest wolna. Dla NVIDIA sprawdź nvidia-smi; brak nvcc sam w sobie nie jest błędem. Dla innych GPU sprawdź obsługę w dokumentacji Ollama.
- wolne miejsce na partycji rzeczywistego katalogu modeli. Zostaw zapas na badania; orientacyjnie 25 GB na runtime i 12B, >=50 GB na oba modele, a więcej jeśli używasz dodatkowych wersji. To rekomendacja, nie wymóg producenta.
- wersję Ollama, listę modeli, systemd/inną metodę startu, port 11434, ewentualnie równoległą instalację w Windows. Nie nadpisuj istniejącego model store; nie pobieraj ponownie już dostępnego tagu bez powodu.
- wersję VS Code i rozszerzeń Copilot/Ollama (także host, na którym się wykonują); sprawdź About, zakładkę Extensions w GUI, aktywny harness sesji i zasady organizacji. Jeśli agent nie ma dostępu do GUI, poproś o odczyt konkretnej informacji lub o działanie użytkownika.
- przed konfiguracją sprawdź tylko istotne ustawienia Ollama i drop-iny bez wypisywania kluczy, tokenów i całego środowiska do czatu. Jeżeli istnieją usługi inne niż Ollama zajmujące port, nie zatrzymuj ich.

### Rozgałęzienie systemu
A. Ubuntu natywne: nie stosuj .wslconfig. Jeżeli karta działa na obecnym kompatybilnym sterowniku, pozostaw go. Jeżeli nie działa, przerwij; zweryfikuj dokumentację Ubuntu/NVIDIA dla konkretnej wersji systemu i obsługę Blackwell, zaproponuj osobny plan instalacji sterownika dopiero po uzgodnieniu (w tym Secure Boot, kernel, restart). Nie instaluj CUDA Toolkit tylko dla uruchomienia gotowego Ollama.

B. Windows + Ubuntu WSL2: sprawdź w Windows (osobny PowerShell):
```powershell
wsl --list --verbose
wsl --version
nvidia-smi
```
W Ubuntu:
```bash
nvidia-smi
free -h
nproc
```
Jeżeli nvidia-smi nie jest w PATH spróbuj /usr/lib/wsl/lib/nvidia-smi. Sterownik pochodzi z Windows; NIE instaluj linuxowych sterowników NVIDIA w WSL. Nie wymuszaj sudo apt install cuda/nvidia-driver. Jeżeli limity 80 GB/14 wątków działają stabilnie, zachowaj je; opcjonalnie 72 GB/14 wątków zostawi więcej pamięci hostowi (dopiero po zgodzie). config/wslconfig.example to przykład do scalenia z %USERPROFILE%\.wslconfig. Backup pliku i zakończenie analiz przed wsl --shutdown (przerywa wszystkie sesje WSL). Docker/SSH nie są domyślną metodą wdrożenia.

C. W przypadku innego hosta/kontenera: zatrzymaj etap, wyjaśnij ograniczenia i uzgodnij lokalny host. Nie zmieniaj sieci ani ustawień kontenera na ślepo.

WARUNEK przejścia dalej: znane środowisko; dostępna GPU albo wyjaśniony brak; wystarczająca pamięć i dysk; stwierdzony stan Ollama oraz portu; zaakceptowany plan. Jeśli GPU jest niedostępna, możliwy jest test na CPU, ale nie jest to docelowy sukces wydajnościowy i wymaga decyzji użytkownika.

## 2. Ollama — instalacja tylko jeśli brak lub niekompatybilność
Sprawdź oficjalne źródła (ZRODLA.md), kompatybilność Gemma 4 i konkretnych tagów z aktualnym runtime. Użyj najnowszego odpowiedniego wydania stabilnego; nie wymuszaj pre-release. Oficjalna wtyczka VS Code wymaga obecnie wersji 1.127+ (stan 23.12.2026), a Ollama 0.17.6+ jest rekomendowana przez wydawcę dla bogatszych metadanych. Nie jest to gwarantowane minimum dla wszystkich modeli — zweryfikuj bieżącą wersję i release notes. Nie aktualizuj działającego runtime bez potrzeby.

Instalator oficjalny może wymagać sudo, tworzyć użytkownika i usługę oraz pobierać binaria. Przed instalacją wskaż to użytkownikowi. Nie uruchamiaj go bez przeglądu.
Jeżeli istnieją wymogi bezpieczeństwa instytucji lub nie ma dostępu internetowego, użyj zatwierdzonego pakietu z oficjalnej dystrybucji i zweryfikuj sumę, jeżeli wydawca ją publikuje.

Przykładowy wariant po zgodzie na pobranie:
```bash
mkdir -p downloads
# Nie zastępuj istniejącego pliku o tej nazwie; wybierz świeżą nazwę.
# W katalogu pakietu:
test ! -e downloads/ollama-install.sh &&
curl --fail --show-error --silent --location --proto '=https' \
  https://ollama.com/install.sh -o downloads/ollama-install.sh
```
Agent ma sprawdzić wynik, źródło, zawartość skryptu, ewentualne zmiany ścieżek/instalacji i wyjaśnić je użytkownikowi. Zapis sumy SHA-256 pomaga śledzić wersję, ale sam nie potwierdza autentyczności bez zaufanego hasha od wydawcy.
```bash
sha256sum downloads/ollama-install.sh
bash -n downloads/ollama-install.sh
```
Tylko po odrębnej zgodzie na rzeczywistą instalację:
```bash
sh downloads/ollama-install.sh
```
Nie uruchamiaj install.sh drugi raz jako automatycznej naprawy. Jeżeli runtime już istnieje i jest poprawny, POMIŃ ten blok.

Sprawdzenie:
```bash
ollama --version
systemctl status ollama --no-pager
curl --noproxy '*' -fsS http://127.0.0.1:11434/api/version
ss -ltn 'sport = :11434'
```
Jeżeli brak systemd, sprawdź czy Ollama uruchomiony jest jako proces użytkownika. Jeśli nie, po zgodzie uruchom pojedynczy `ollama serve` w oddzielnym terminalu z ustawieniami środowiskowymi z przykładu (nie równolegle z aktywnym service). Nie zmieniaj PID 1 ani systemd w WSL automatycznie.

Nie używaj endpointu 0.0.0.0, publicznego proxy, tunelu, kluczy API lub przekierowania portów do sieci. W WSL lokalne przekazywanie portów Windows↔WSL może występować; nie zmieniaj firewalla, tylko zweryfikuj z którego hosta dany komponent korzysta.

## 3. Konfiguracja runtime
Najpierw odczytaj właściwy unit i istniejące drop-iny; nie zapisuj do raportu sekretów. Jeśli nasłuch lokalny jest inny niż oczekiwany, zatrzymaj i uzgodnij. Przy nowej instalacji systemd wprowadzaj ustawienia w osobnym pliku o unikalnej nazwie, zamiast zmieniać główny unit. Skopiuj config/ollama-gemma4.conf.example dopiero po sprawdzeniu i zaakceptowaniu. Przykład czynności (warunkowo):
```bash
sudo install -d -m 0755 /etc/systemd/system/ollama.service.d
# Jeżeli plik już istnieje, przerwij; uzgodnij kopię i scalanie zamiast nadpisywać.
sudo test ! -e /etc/systemd/system/ollama.service.d/90-gemma4-local.conf &&
sudo install -m 0644 config/ollama-gemma4.conf.example \
  /etc/systemd/system/ollama.service.d/90-gemma4-local.conf
```
Po zaakceptowaniu restartu (przerywa bieżące zapytania do Ollama):
```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
systemctl is-active ollama
curl --noproxy '*' -fsS http://127.0.0.1:11434/api/version
ss -ltn 'sport = :11434'
```
Jeśli service nie działa, odczytaj ograniczony fragment `journalctl -u ollama -n 50 --no-pager` i zredaguj ewentualne dane. Nie instaluj dodatkowych sterowników. Sprawdź również, czy inny drop-in nie nadpisuje parametrów.

Parametry początkowe:
| Parametr | Wartość | Intencja |
|---|---|---|
| OLLAMA_HOST | 127.0.0.1:11434 | lokalny API |
| OLLAMA_NO_CLOUD | 1 | wyłączenie funkcji chmurowych Ollama; sprawdź log |
| OLLAMA_FLASH_ATTENTION | 1 | optymalizacja attention, jeśli backend wspiera |
| OLLAMA_KV_CACHE_TYPE | q8_0 | niższy koszt pamięci KV cache |
| OLLAMA_CONTEXT_LENGTH | 16384 | bezpieczniejszy start; 32768 i 64000 dopiero po testach |
| OLLAMA_NUM_PARALLEL | 1 | ograniczenie presji pamięci |
| OLLAMA_MAX_LOADED_MODELS | 1 | nie ładuj kilku modeli do RAM/VRAM |
| OLLAMA_KEEP_ALIVE | 5m | możliwość pomiaru; zwolnienie po przerwie |

Nie wymuszaj liczby wątków CPU ani GPU layers zanim nie poznasz sprzętu. Obliczenia GPU powinny dominować dla 12B. Dla hybrydy testuj wydajność i pozostaw zasoby dla pipeline'ów. Opcjonalnie num_thread w API/Modelfile (tylko po potwierdzeniu wsparcia wersji), kilka wartości porównawczych np. 6/10/14, bez przyjmowania że więcej = szybciej. Zachowaj domyślne parametry sampling modelu; temperatura nie jest uniwersalnym sposobem poprawy jakości rozumowania.

## 4. Model główny — etap A
Przed pobraniem zastosuj `DOBOR_MODELU.md`. Jeżeli diagnoza wskazuje, że 12B jest nieodpowiedni, zatrzymaj etap i przedstaw użytkownikowi mniejsze warianty wraz z dokładnym tagiem, kosztem i ograniczeniami. Nie pobieraj alternatywy bez zgody. Testy poniżej dotyczą 12B; dla uzgodnionego mniejszego modelu jawnie podaj jego tag parametrem `--model`.

Po sprawdzeniu miejsca, taga i zgodzie na pobranie (około 8 GB plus ewentualne pliki runtime):
```bash
export OLLAMA_HOST=127.0.0.1:11434
ollama pull gemma4:12b-it-q4_K_M
ollama list
ollama show gemma4:12b-it-q4_K_M
```
Zapisz tag i identyfikator/digest z listy (jeżeli API udostępnia konkretny digest). Unikaj :latest / :cloud dla odtwarzalności i lokalności. Dokładne znaczenie quant/modelu weryfikuj na stronie taga. Nie wymuszaj ponownego pobrania, jeśli jest już dostępny.

Po pobraniu:
```bash
python3 scripts/test_local_model.py --context 8192 --repeat 2
ollama ps
nvidia-smi
```
Zapis z pomiaru: pierwsza próba może obejmować ładowanie; druga może skorzystać z cache. Skrypt nie zapełnia całego kontekstu i mierzy odpowiedź na ten sam krótki prompt. Rzeczywista responsywność w agent mode wymaga oddzielnego testu.

Stopniowo, jeśli brak problemów pamięciowych, wykonuj pojedyncze etapy:
```bash
python3 scripts/test_local_model.py --context 16384 --repeat 2 --tool-test
# po sprawdzeniu wolnej VRAM, RAM i ollama ps:
python3 scripts/test_local_model.py --context 32768 --repeat 2
# tylko jeśli zasoby i responsywność pozwalają:
python3 scripts/test_local_model.py --context 64000 --repeat 2 --tool-test
```
Za każdym razem sprawdź `ollama ps` (GPU/CPU, rzeczywisty CONTEXT) i `nvidia-smi`; API /api/ps może zwrócić dodatkowe pola, zależnie od wersji. Porównuj cold/warm, prompt eval tok/s, generation tok/s, czas całkowity, załadowany model i rzeczywisty kontekst. Podczas testu nie uruchamiaj GPU-heavy analiz ONT/Dorado ani dużych obliczeń RAM. Zostaw zapas dla pulpitu, najlepiej około 1–2 GB VRAM jeśli możliwe, oraz kilkanaście GB RAM. Przy OOM/swap thrashing/zwisach zatrzymaj dalsze zwiększanie kontekstu, zwolnij tylko swój model po potwierdzeniu, zmniejsz kontekst i powtórz. W przypadku braku obsługi q8_0/flash attention w logach uzgodnij test z ustawieniem domyślnym.

Ollama zaleca 64K dla agentów i coding tools (64000). Jest to docelowy test, nie obietnica zmieszczenia w RTX 5070 Ti. 16K/32K są etapami dla małych zadań. Jeśli 64K wymusza istotny offload/latencję, wybierz najwyższy zmierzony stabilny kontekst i dokumentuj ograniczenia agentowego wykorzystania. Upewnij się, że klient nie wymusza 256K z model metadata.

Skrypt --tool-test wysyła tylko fikcyjne wywołanie get_fixture_count, nie wykonuje dowolnego kodu modelu. Poprawne wywołanie API NIE dowodzi działania narzędzi Copilot. Jeżeli model pomyli wywołanie narzędzia, nie uznawaj testu za zaliczony; sprawdź tag, wersję i prompt.

## 5. Integracja z GitHub Copilot Agent w VS Code
Rozróżnij: GitHub Copilot używany do wdrożenia może być chmurowym modelem. Po wdrożeniu chcemy świadomie wybrać lokalny model dla nowych sesji. VS Code Agent Host/harness, dostawca modelu i miejsce uruchamiania narzędzi to trzy różne rzeczy.

1. W UI Help → About potwierdź wersję VS Code i w Extensions obecność działających rozszerzeń GitHub Copilot/Copilot Chat. Nie aktualizuj wszystkich rozszerzeń; jeśli wymagany upgrade VS Code, zapytaj i wykonaj wyłącznie oficjalnym kanałem, po sprawdzeniu typu instalacji (deb/snap/inna).
2. Zainstaluj oficjalne rozszerzenie Ollama, identyfikator `ollama.ollama`, z Visual Studio Marketplace: https://marketplace.visualstudio.com/items?itemName=ollama.ollama. Zweryfikuj wydawcę i wymagania. W natywnym Ubuntu po zgodzie można użyć `code --install-extension ollama.ollama`; w Remote WSL sprawdź UI, gdzie musi być instalowane i gdzie jest serwer. Nie instaluj starszego, wycofanego BYOM providera. Jeśli stary wbudowany provider jest skonfigurowany, nie usuwaj go automatycznie; najpierw backup i rozstrzygnięcie konfliktu.
3. Uruchom Chat: Manage Language Models; ewentualnie Ollama: Refresh Models oraz Ollama: Diagnose Models; sprawdź kanał Output → Ollama. Jeżeli lista jest pusta, ustal host rozszerzenia, loopback i wersję serwera. W razie potrzeby Reload Window po uzgodnieniu. Model musi widnieć w model picker z prawidłowym tagiem/oznaczeniem Ollama; nie wybieraj Auto.
4. W Copilot harness według aktualnej dokumentacji VS Code (grudzień 2026) funkcja BYOK w Agent Host jest eksperymentalna. Sprawdź w Settings opcję `chat.agentHost.byokModels.enabled`; jeśli dostępna, zaakceptowana i dopuszczona przez politykę, scal tylko ten klucz (config/vscode-settings.example.json) z istniejącą konfiguracją, bez zastępowania całego settings.json. Klucz może wymagać konkretnego zakresu (użytkownik/host); potwierdź w UI. Zachowaj logowanie GitHub, jeśli wymagane. Nie ustawiaj tokenu GitHub w pliku.
5. Wybierz właściwy tryb sesji i model w Chat/Agent. Dla współczesnego Copilot Agent Host lokalny provider powinien działać w lokalnej sesji; w dokumentacji z 23.12.2026 hosty zdalne (w tym WSL/SSH w trybie remote agent host) otrzymują tylko publiczne HTTPS endpointy, więc loopback Ollama nie jest tam dostępny. Nie próbuj omijać tego przez wystawienie serwera. Sama instalacja rozszerzenia w WSL nie gwarantuje sukcesu. Jeśli użytkownik pracuje w WSL, potwierdź czy UI oferuje lokalną sesję obsługującą projekt i endpoint oraz czy rozmowa i narzędzia działają zgodnie z oczekiwaniami. Nie zmieniaj lokalizacji projektów (np. z ext4 na /mnt/c). Starszy Local harness ma zapowiedziane wygaszenie w lutym 2027, więc nie buduj na nim konfiguracji jako rozwiązaniu długofalowym.
   W edytorowym Chat utwórz nową sesję; na komputerze źródłowym właściwe menu wyboru harnessu otwierała ikona różdżki obok **Copilot**. Wybierz **Local** jako harness, a następnie oddzielnie wybierz model w sekcji Ollama. Etykieta Local określająca miejsce działania nie oznacza automatycznie tego harnessu. Dostępność Local zależy od wersji i polityki; nie zakładaj, że sama zmiana ustawień ją przywróci. Szczegóły: `RAPORT_WDROZENIA.md`.
6. Sprawdź kontekst ustawiany przez integrację. Dokumentacja Ollama dla VS Code zaleca 64K; jeżeli testy pozwalają, ustaw w serwerze/Ollama Settings 64000 i odśwież okno. Weryfikuj rzeczywisty CONTEXT i GPU/CPU w ollama ps w trakcie zapytania. Nie zakładaj, że wyświetlany maxInputTokens to efektywny przydział. Gdy klient wymusza za duży kontekst, zmniejsz go, jeśli oficjalna integracja to wspiera, albo zgłoś ograniczenie.
7. Zweryfikuj wyraźnie model/harness/host oraz ślady lokalnej inferencji (ollama ps podczas żądania, aktywność GPU, logi rozszerzenia) i faktyczne użycie narzędzi. Wyłącz Auto/fallback, nie wprowadzaj nieznanych ustawień z internetu. Nie dowodzi to całkowitego braku innych połączeń Copilot; zapisz ograniczenia. Nie używaj w testach danych wrażliwych.
8. Jeśli model nie jest widoczny w Agent, choć jest widoczny w Chat, albo nie działa tool calling, oznacz integrację Agent jako FAIL/WARN i wskaż, gdzie ograniczenie występuje. Dopiero po akceptacji można rozważyć niezależne rozszerzenie Cline lub Continue uruchamiane w tym samym środowisku co Ollama. To nie jest GitHub Copilot Agent i nie wolno przedstawić go jako spełnienia tego samego kryterium.

## 6. Test akceptacyjny rzeczywistego agenta
Bez produkcyjnych danych i poza właściwym repozytorium badawczym. Użyj sandbox-test/README.md.
A. W nowej sesji Agent wybierz Gemma 4 12B w pickerze. Daj zadanie:
"Przeczytaj sandbox-test/fixture.tsv. Utwórz w sandbox-test/ skrypt sum_counts.py korzystający wyłącznie z biblioteki standardowej Python, który sumuje count według sample. Uruchom go na fixture i pokaż posortowany wynik. Dodaj test. Nie zmieniaj fixture ani innych plików. Nie używaj sieci."
B. Użytkownik potwierdza dozwolone polecenia. Oczekuj TEST_A=47, TEST_B=5 oraz rzeczywiście utworzonych plików i wyników terminala. Sprawdź, czy model użył narzędzi odczytu/edycji/terminala (historia narzędzi). Sprawdź wynik niezależnie, np. awk bez zmiany fixtury lub ręcznie. Sprawdź, czy test błędu nieistniejącego pliku nie generuje zmyślonych danych.
C. Rozróżnij API PASS, Chat PASS i Agent PASS. Jeśli nie ma dowodów, oznacz NIEZWERYFIKOWANE/WARN. Potwierdź, że wybrany model lokalny pozostał aktywny, a nie fallback. Używaj pojedynczego modelu i małej liczby narzędzi; nie aktywuj MCP ani web search w testach.
D. Późniejsze zastosowanie bioinformatyczne: najpierw mały, odseparowany projekt z publicznymi lub syntetycznymi tabelami TSV; porównuj wykonane testy, waliduj typy plików, ścieżki, brak danych oraz odtwarzalność. LLM nie zastępuje walidacji metod biostatystycznych.

## 7. Drugi model — etap B (opcjonalny)
W porozumieniu z użytkownikiem, gdy pierwszy działa stabilnie:
```bash
ollama pull gemma4:26b-a4b-it-q4_K_M
ollama list
ollama show gemma4:26b-a4b-it-q4_K_M
```
Rozmiar w katalogu Ollama: ok. 18 GB. GPU nie mieści całego pakietu wraz z kontekstem; oczekuj hybrydy. MoE aktywuje ok. 3,8–4B parametrów na token, ale pozostałe wagi muszą być dostępne w pamięci. Duży RAM nie zapewnia prędkości VRAM. Przed załadowaniem upewnij się, że poprzedni model nie jest używany; po zgodzie `ollama stop gemma4:12b-it-q4_K_M` zwalnia model bez usuwania plików. Nie przerywaj zadań innych osób.
Powtórz benchmark od 8192/16384, potem 32768/64000 tylko gdy stabilnie, i test agenta na oddzielnej kopii sandbox-test. Porównaj poprawność kodu, liczbę błędnych wywołań narzędzi, czas, pamięć, zdolność ukończenia zadania. Nie oceniaj tylko tok/s. Nie zakładaj, że 26B zawsze daje lepszy wynik.

Warianty dalsze, tylko po pomiarach i oddzielnej akceptacji:
- 12B Q8_0 (ok. 13 GB) — wyższa precyzja wag, mniejszy zapas na kontekst; nie zakładaj 100% GPU przy 32/64K.
- E4B Q4_K_M (~6,6 GB) — lżejszy, gdy agent wymaga dużego kontekstu lub równoległej pracy GPU.
- 31B Q4_K_M (~20 GB) — Dense, wolniejszy przy offloadzie; nie instalować domyślnie.
- 26B MoE na llama.cpp jako osobny, odwracalny eksperyment: aktualny wspierający Gemma 4 build CUDA dla Blackwell (sm_120), sprawdzenie GGUF i sumy/publishera; lokalny llama-server na osobnym loopback porcie (np. 8080, o ile wolny). Jego aktualne opcje --n-cpu-moe / --cpu-moe pozwalają przenosić eksperckie wagi do RAM (dokładne flagi przez --help i dokumentację). Ustal kontekst oraz liczbę wątków benchmarkiem, porównaj z Ollama. Instalacja kompilatora/CUDA Toolkit i integracja OpenAI-compatible API wymagają osobnego planu; nie są konieczne do podstawowego Ollama. Nie instaluj równoległego runtime ani toolkit dla samej optymalizacji w ciemno.

## 8. Najczęstsze problemy
| Objaw | Bezpieczna reakcja |
|---|---|
| nvidia-smi nie działa | Rozstrzygnij host/WSL i sterownik; STOP, nie instaluj linuxowego sterownika w WSL. |
| ollama ps pokazuje CPU zamiast GPU | Sprawdź wolną VRAM, logi runtime, zgodność Blackwell i sterownik; nie reinstaluj sterownika automatycznie. |
| Port 11434 zajęty lub nasłuch publiczny | Zidentyfikuj usługę i uzgodnij zmianę; nie kill/pkill, nie otwieraj firewalla. |
| Brak RAM, OOM, mocny swap | Zmniejsz kontekst, ogranicz równoległość do 1, zatrzymaj tylko własny model; nie zwiększaj swap jako rozwiązania wydajności. |
| Model działa w CLI, lecz nie VS Code | Sprawdź host rozszerzenia, /api/version, model picker, wersję, Refresh/Diagnose Models. |
| Chat działa, Agent nie | Sprawdź narzędzia, tool calling, harness, eksperymentalne BYOK, polityki. Nie włączaj publicznego endpointu. |
| Copilot wybiera cloud/Auto | Przerwij test; ręcznie wybierz model lokalny. Jeżeli wymuszenie nie działa, oznacz FAIL. |
| Za mały kontekst lub przycięcia | Weryfikuj rzeczywisty CONTEXT, ogranicz pliki i narzędzia; zwiększ stopniowo tylko gdy pamięć pozwala. |
| Brak dostępu do internetu/sandbox | Nie wyłączaj zabezpieczeń. Poproś o określoną dozwoloną czynność użytkownika. |

## 9. Wycofanie zmian
- Model: `ollama stop <dokładny-tag>` po akceptacji zwalnia z pamięci (nie usuwa danych). Usunięcie modelu z dysku wymaga osobnej decyzji; nie kasuj globalnie ~/.ollama ani /usr/share/ollama.
- Systemd: usuń po zgodzie tylko dokładnie utworzony przez to wdrożenie plik 90-gemma4-local.conf, jeśli nie istniał przed instalacją; jeśli zmieniano istniejący plik, przywróć jego konkretną kopię. Potem daemon-reload, restart usługi po zakończeniu bieżących zapytań i sprawdzenie API. Nie używaj systemctl revert w ciemno (może usunąć inne drop-iny).
- VS Code: cofnij tylko nowe klucze z kopii lub ręcznie przywróć ich poprzednie wartości. Nie resetuj całego profilu. Odinstalowanie nowego rozszerzenia po zgodzie; nie usuwaj Copilot.
- WSL2: przywróć konkretną kopię .wslconfig, jeśli w ogóle zmieniono; restart wsl --shutdown po zakończeniu analiz.
- Runtime: jeśli zainstalowano nową usługę i użytkownik chce ją odinstalować, najpierw sprawdź oficjalną procedurę i ustal zakres danych do zachowania. Nie używaj niezweryfikowanej procedury usuwania.
- Rozpakowany pakiet nie zmienia systemu sam. Zachowaj raport. Zakończenie: PASS dopiero po wykazaniu rzeczywistego lokalnego modelu w Copilot Agent (lub wyraźnie odnotuj ograniczenie), a nie po samym pobraniu.

## 10. Ustalenie konfiguracji do codziennej pracy
Wybierz model odpowiedni do zmierzonych zasobów i wyniku testów; 12B jest pierwszym kandydatem, a dla słabszego sprzętu przedstaw E4B/E2B jako alternatywę do akceptacji. Testuj kontekst stopniowo; 64K tylko o ile zmierzone stabilnie. Raport ma zawierać realne wyniki, nie ogólne szacunki token/s z internetu. Nie włączaj Auto Approve.

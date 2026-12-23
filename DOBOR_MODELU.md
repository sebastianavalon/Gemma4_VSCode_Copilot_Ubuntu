# Dobór Gemma 4 do słabszego komputera

Stan katalogu Ollama: 23.12.2026. **Przed pobraniem sprawdź ponownie tagi i rozmiary.** Sprzęt drugiego komputera nie został jeszcze zmierzony, więc nie da się rzetelnie wybrać modelu ani obiecać określonej szybkości.

## 1. Diagnostyka bez instalacji

W otwartym pakiecie uruchom:

```bash
bash scripts/diagnostics.sh
```

Sprawdź system i hosta (natywny Linux, WSL2 lub inny), CPU, faktycznie dostępną RAM i swap, GPU oraz **wolną**, nie tylko całkowitą VRAM. Ustal rzeczywisty katalog modeli Ollama i wolne miejsce na jego partycji; w WSL sprawdź również limity dystrybucji i wolne miejsce dysku hosta. Przy współdzielonym komputerze sprawdź aktualne obciążenie i nie przerywaj zadań innych osób.

Jeśli diagnostyka NVIDIA nie pokazuje karty, nie zakładaj, że GPU nie istnieje: sprawdź typ GPU oraz aktualną [listę obsługiwanych urządzeń Ollama](https://docs.ollama.com/gpu). W WSL sterownik NVIDIA należy do Windows; nie instaluj linuxowego sterownika jądra w WSL. Na innym systemie dopasuj procedurę do jego dokumentacji.

## 2. Kandydaci

| Dokładny tag | Rozmiar pobrania, w przybliżeniu | Wybór do rozważenia |
|---|---:|---|
| `gemma4:12b-it-q4_K_M` | 8,0 GB | Pierwszy kandydat; sprawdzony na komputerze źródłowym z 16 GB VRAM. |
| `gemma4:e4b-it-q4_K_M` | 6,6 GB | Mniejsza alternatywa, gdy 12B nie ma rozsądnego zapasu lub działa zbyt wolno. |
| `gemma4:e2b-it-q4_K_M` | 4,6 GB | Najmniejsza z tych opcji; warto rozważyć przy większym ograniczeniu zasobów. |

E2B i E4B oznaczają warianty o efektywnej wielkości; nie należy traktować tych liczb jako całkowitego rozmiaru wag w pamięci. Mniejszy model może być szybszy, ale może też gorzej wykonywać złożone zadania i wywołania narzędzi. Porównuj faktyczne wyniki, nie tylko rozmiar lub tokeny/s.

Rozmiar pobrania **nie jest wymaganą ilością VRAM ani RAM**. Pamięć zajmują również runtime, kontekst/KV cache, inne programy i ewentualny offload; RAM oraz VRAM nie sumują się w jedną równie szybką pamięć. Pozostaw zapas na system i pracę użytkownika. Jeśli brakuje miejsca albo nie da się oszacować bezpieczeństwa testu, zatrzymaj się.

## 3. Decyzja i zgoda

1. Porównaj zmierzoną wolną pamięć i dysk z rozmiarami kandydatów, uwzględniając dodatkowy zapas. Sprawdź zgodność GPU oraz wersję Ollama.
2. Przedstaw 12B jako pierwszy kandydat. Jeśli jego użycie nie jest bezpieczne lub sensowne, przedstaw E4B/E2B z dokładnymi tagami, kosztami i kompromisem jakości. CPU/offload jest możliwy, ale może być wolny i nie jest dowodem działania na GPU.
3. **Przed pobraniem** poproś o zgodę na konkretny tag, po potwierdzeniu wersji runtime i miejsca. Jeżeli mniejszy wariant ma zastąpić 12B jako pierwszy test, najpierw uzgodnij to wprost; nie pobieraj alternatywy automatycznie.
4. Pobierz tylko zaakceptowany model. 26B wymaga oddzielnej zgody i nie jest domyślną propozycją dla słabszej maszyny. W jednym momencie ładuj jeden model; nie zatrzymuj cudzych zadań.

## 4. Ostrożny pomiar

Najpierw wykonaj krótki test na syntetycznych danych przy małym kontekście. Przykład wyłącznie po uzgodnieniu i pobraniu E4B:

```bash
python3 scripts/test_local_model.py --model gemma4:e4b-it-q4_K_M --context 4096 --repeat 2 --tool-test
```

Podczas testu obserwuj `ollama ps`, wolną pamięć RAM i odpowiednie narzędzie GPU, np. `nvidia-smi`. Zanotuj żądany i rzeczywisty kontekst, podział CPU/GPU, czas oraz to, czy model poprawnie wykonał test narzędzia. 8192, 16384, 32768 i 64000 sprawdzaj pojedynczo dopiero przy wystarczającym zapasie i dobrej responsywności. Przy OOM, intensywnym swapie lub niestabilności przerwij zwiększanie kontekstu i uzgodnij dalsze kroki. Krótki prompt **nie testuje pełnego wypełnienia kontekstu**.

Przed decyzją o codziennym modelu osobno wykonaj test agenta na `sandbox-test/`, zgodnie z planem. API tool calling nie dowodzi poprawnego działania narzędzi w VS Code.

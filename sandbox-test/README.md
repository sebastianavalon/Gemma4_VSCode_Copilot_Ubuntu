# Fikcyjne dane do sprawdzania Copilot Agent
Wynik sumowania w fixture.tsv ma wynosić TEST_A=47, TEST_B=5.
Po wybraniu modelu lokalnego w Copilot Agent poproś go o odczyt tego pliku,
utworzenie WYŁĄCZNIE w tym katalogu skryptu `sum_counts.py` (biblioteka standardowa)
oraz uruchomienie `python3 sandbox-test/sum_counts.py sandbox-test/fixture.tsv`
z katalogu głównego pakietu. Następnie poproś o dodanie testu bez zmiany danych wejściowych.
Oczekiwany wynik posortowany: TEST_A 47; TEST_B 5. Zatwierdzaj polecenia po przeczytaniu.
Nie pozwalaj agentowi modyfikować oryginalnego fixture.tsv ani innych katalogów.
Sprawdź, czy agent naprawdę wykonał odczyt, zapisał skrypt i uruchomił go,
a nie tylko zasugerował kod w czacie. W drugim teście model ma zgłosić niepowodzenie
na nieistniejącym pliku, zamiast wymyślać wartości.

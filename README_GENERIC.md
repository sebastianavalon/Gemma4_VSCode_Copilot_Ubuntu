# Gemma4 VS Code Copilot Workflow

## Opis projektu
Ten projekt to kompletny zestaw dokumentacji i skryptów służących do wdrażania, testowania oraz monitorowania wydajności modeli językowych (z naciskiem na model Gemma4) w środowisku lokalnym.

## Cel workflow
Głównym celem tego workflow jest zapewnienie powtarzalnego i bezpiecznego procesu:
- Wyboru odpowiednich parametrów modelu.
- Konfiguracji środowiska wykonawczego (Ollama, VS Code).
- Przeprowadzania testów wydajnościowych i jakościowych w kontrolowanym środowisku (sandbox).
- Dokumentowania każdego etapu wdrożenia w sposób przejrzysty i ustrukturyzowany.

## Schematyczny przebieg workflow
```mermaid
graph TD
    A[Wybór Parametrów Modelu] --> B[Konfiguracja Środowiska]
    B --> C[Testy w Sandboksie]
    C --> D[Dokumentacja i Raportowanie]
    D --> E[Wdrożenie Finalne]
    E -->|Iteracja| A
```


# Erros e mitigações

Registro de erros que já aconteceram, para não voltarem. Cada entrada diz o que
mudou, o que quebrou, por que quebrou e o que impede a repetição.

Diferente de `docs/decisions/`: lá fica **por que algo foi feito assim**. Aqui fica
**o que deu errado e qual guarda existe agora**.

## Como usar

- **Antes de mexer** numa área, procure aqui pelo módulo ou pela tag.
- **Depois de corrigir** um erro que custou mais que alguns minutos, acrescente uma
  entrada no topo da lista, na mesma resposta ou commit da correção.
- A coluna que importa é **Guarda**: um teste, uma regra de CI ou uma linha de
  convenção. Entrada cuja guarda é "tomar cuidado" não é mitigação; diga isso
  explicitamente como **sem guarda** para ficar visível.
- Nunca apague uma entrada. Se a guarda mudar, atualize e date.

## Modelo

```markdown
### AAAA-MM-DD · título curto · `tag` `tag`

- **Mudança:** o que foi feito quando o erro apareceu.
- **Sintoma:** o que se viu, com o texto do erro quando curto.
- **Causa:** a raiz, não o sintoma.
- **Correção:** o que resolveu, com commit ou PR.
- **Guarda:** o que impede de voltar. Ou **sem guarda**, e por quê.
```

---

## Entradas

### 2026-10-08 · Front do salão consumia campos que a API nunca devolveu · `frontend` `contrato`

- **Mudança:** salão refeito com o design Portal (PRs #34 e #35).
- **Sintoma:** toda mesa aparecia livre e o toque não mostrava consumo, mesmo com
  comanda aberta no banco. Nenhum erro no console.
- **Causa:** os tipos do front foram escritos a partir do `API_ENDPOINTS.md`, que é
  feito à mão e não confere com o código. Ele documenta `occupiedTabCount` na mesa e
  `GET /api/restaurant/menu-items` acessível ao garçom. Nenhum dos dois é verdade.
  O front também esperava `{ tabs: [...] }` onde vem um array, `item.price` onde vem
  `lineTotal` e `createdAt` onde vem `openedAt`. TypeScript não pega: o tipo diz o que
  o servidor *deveria* mandar.
- **Correção:** `d583615`, PR #36. Tipos refeitos campo a campo a partir dos
  `*Response.java`; ocupação passou a vir de `GET /tabs`.
- **Guarda:** parcial. O `API_ENDPOINTS.md` foi apagado. No lugar dele,
  `docs/api-endpoints.md` é gerado dos controllers por
  `scripts/generate-api-endpoints.py`, e o CI falha se ele estiver desatualizado.
  O `CLAUDE.md` diz que o formato de corpo e resposta vem do `*Request`/`*Response`.
  Ainda **sem guarda automática** para os campos: nenhum teste compara o tipo TS com
  a resposta real.

### 2026-10-08 · Corpos de transferir, juntar e trocar de mesa com nomes errados · `frontend` `contrato`

- **Mudança:** mesmos PRs #34 e #35.
- **Sintoma:** as três ações respondiam 400 ou agiam ao contrário.
- **Causa:** o front mandava `destinationTabId` e `tableId`; o backend espera
  `toTabId`, `mergedTabId` e `diningTableId`. Na junção, a comanda do caminho é a que
  **fica**, e a do corpo é a absorvida (decisão T14 da 3.6); o front invertia.
- **Correção:** `d583615`.
- **Guarda:** os `*Request.java` documentam o corpo no Javadoc. **Sem guarda
  automática** no front.

### 2026-10-08 · Erro de tipo do front chegou à `main` · `frontend` `ci`

- **Mudança:** PR #35 passou a aceitar `'ADMIN'` na rota do caixa.
- **Sintoma:** `npm run build` falhava com
  `Type '"ADMIN"' is not assignable to type 'Destination'`.
- **Causa:** o CI só roda `./mvnw clean install`. Nada constrói o front, então o PR
  passou verde com o build quebrado.
- **Correção:** `d583615`. O ADMIN já alcança todas as áreas por `destinationsFor`.
- **Guarda:** `.github/workflows/frontend.yaml` roda `npm ci` e `npm run build` em
  todo PR que mexe em `frontend/**`.

### 2026-10-07 · `docker compose` não existe na máquina de dev · `ambiente`

- **Mudança:** nenhuma; seguir o comando do `CLAUDE.md`.
- **Sintoma:** `unknown shorthand flag: 'f' in -f`.
- **Causa:** a máquina tem o binário standalone `docker-compose` v2, não o plugin
  `docker compose`.
- **Correção:** usar `docker-compose -f docker-compose.dev.yml up -d`.
- **Guarda:** **sem guarda**. Os dois comandos deveriam constar no README.

### 2026-10-03 · Troca de mesa perdia campos da comanda em silêncio · `restaurant` `domínio`

- **Mudança:** task 3.6, troca de mesa feita como "abrir comanda nova + juntar" (T5).
- **Sintoma:** depois do `/move`, a comanda nova perdia `guestCount`, `splitGroup`, a
  taxa de serviço desligada e o `openedAt`. Achado por teste e revisão, não em produção.
- **Causa:** cada campo do `Tab` precisa ser ensinado a viajar na junção. Campo novo
  não ensinado some sem erro.
- **Correção:** PR #23.
- **Guarda:** `TabFieldCarryOverTest` lê os campos por reflexão e quebra o build em
  campo novo não classificado.

### 2026-09-25 · Teste de limite de login instável · `identity` `teste`

- **Mudança:** nenhuma; o teste falhava em máquina carregada.
- **Sintoma:** 429 `PASSWORD_CHECK_SLOT_TIMEOUT` onde se esperava 401.
- **Causa:** a rajada de 100 logins rodava 10 por vez num IP com 3 vagas de
  verificação de senha. As 7 na fila esperavam o BCrypt e estouravam o timeout de 2 s.
- **Correção:** PR #16. A rajada roda com `maxConcurrentPasswordChecksPerIp` threads.
- **Guarda:** o próprio teste, agora determinístico.

### 2026-09-18 · Armadilhas do Spring Boot 4 / Framework 7 · `app` `erro-http` `boot4`

- **Mudança:** fundação transversal, task 0.5b.
- **Sintoma:** 26 testes da 0.4 quebraram; 401 do identity viraram 422.
- **Causa:** comportamentos que mudaram da linha 6 para a 7:
  - `@RestControllerAdvice(basePackages=...)` não ganha precedência sobre advice
    global. Os dois empatam em `LOWEST_PRECEDENCE` e decide a ordem do scan.
  - `ProblemDetail.type` nasce `null` e some do JSON.
  - `SecurityProperties.DEFAULT_FILTER_ORDER` foi para `SecurityFilterProperties`.
  - Só `@Controller` registra handler; `@RequestMapping` na classe não basta.
  - `AccessDeniedException` de `@PreAuthorize` cai no advice; sem handler vira 500.
  - Validação de `@RequestParam`/`@PathVariable` lança
    `HandlerMethodValidationException`, não `ConstraintViolationException`.
- **Correção:** `AuthExceptionHandler` com `@Order(HIGHEST_PRECEDENCE)` e mapeamentos
  explícitos.
- **Guarda:** testes de erro RFC 7807 da 0.5b e `http/03-errors.http`.

---

## Problemas conhecidos ainda sem correção

| Problema | Onde | Desde |
|---|---|---|
| Banco zerado dá 500 no primeiro boot (`SinglePropertyId`) | `app` | — |
| Comanda de origem esvaziada continua ocupando a mesa | 3.6, decisão T6 | 2026-10-03 |
| Desfazer de `READY` sem preparo volta a `PENDING` | 3.5, item #21 | 2026-09-27 |
| Caixa e cozinha do front não foram conferidos contra a API | `frontend` | 2026-10-08 |

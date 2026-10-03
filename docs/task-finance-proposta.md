# Proposta — módulo `finance`

> **Rascunho aguardando decisões do Ruan.** Nenhuma linha de código escrita.
> Decidido até agora: duas datas na saída (competência + pagamento) e módulo próprio
> `finance`, lendo `billing.api` e uma porta nova em `restaurant.api`.

## Por que duas tasks e não uma

| Task | Entrega | Estimativa |
|---|---|---|
| **F1 — saída de dinheiro** | O agregado `Expense`, categorias, contas a pagar, rotas, migration | ~600 linhas |
| **F2 — resumo financeiro** | Agregação, comparação de períodos, as frases determinísticas, fechamento do dia | ~500 linhas |

A F1 entrega valor sozinha: no dia seguinte ao merge o `ADMIN` já registra despesa e vê o
que saiu. A F2 depende da F1 ter dados. Numa task só, a revisão não caberia em três rodadas.

---

## F1 — a saída de dinheiro

### O agregado

Uma saída guarda, pelas duas datas decididas:

| Campo | Papel |
|---|---|
| `accrualDate` | A que mês a despesa pertence — o aluguel de outubro é de outubro |
| `paidAt` | Quando o dinheiro saiu; **nulo** enquanto é conta a pagar |
| `dueDate` | Vencimento, para o alerta e a projeção de caixa |
| `amount` | `Money`, nunca `double` |
| `category` | A conta contábil simplificada (ver pergunta aberta) |
| `method` | `PaymentMethod`, o mesmo enum da entrada |
| `supplierName` | Texto livre no v1; cadastro de fornecedor é task própria |
| `employeeId` | `User`, só quando a categoria é folha |
| `description` | O que foi |
| `cashDrawerSessionId` | Quando sai da gaveta, amarra no turno |

Comportamento de negócio, não setter:
- `Expense.toPay(...)` — nasce como conta a pagar, sem `paidAt`
- `Expense.paidNow(...)` — nasce já paga, que é o caso do balcão
- `expense.pay(method, at, by)` — quita uma conta a pagar
- `expense.cancel(reason, by, at)` — **nunca apaga**, igual ao resto do sistema
- `expense.isOverdue(today)`, `expense.isPaid()`

### A amarra com o caixa

Saída em dinheiro vivo precisa sair da gaveta, senão a conferência do turno não fecha. Isso
reaproveita o `CashMovementType.CASH_DROP` que já existe? **Não**: sangria é dinheiro que vai
para o cofre, não despesa. Precisa de um tipo novo de movimento de caixa, ou a despesa em
dinheiro referencia o turno sem virar movimento. **Ponto em aberto.**

### Rotas

```
POST   /api/finance/expenses                  registra saída (paga ou a pagar)
GET    /api/finance/expenses?from&to&category&paid
POST   /api/finance/expenses/{id}/payment     quita conta a pagar
POST   /api/finance/expenses/{id}/cancel      com motivo
GET    /api/finance/payables?until            o que vence até a data
```

Perfil: **`ADMIN` só.** Despesa é dado sensível e a recepção não registra aluguel. **Confirmar.**

---

## F2 — o resumo, sem IA

Agregação mais comparação com o período anterior mais limiar em `setting`. Cada frase é uma
conta com um `if`, nada probabilístico.

### O que entra na receita

Já existe tudo, falta somar:

| Fonte | Como |
|---|---|
| Consumo do restaurante | `charge` tipo `TabCharge`, por data de lançamento |
| Diária do hotel | `charge` tipo `RoomNightCharge` — zero até o hotel existir |
| Desconto e ajuste | `AdjustmentCharge`, que reduz a receita |
| Estorno de pagamento | `payment` em `REFUNDED`, que reduz o caixa |

### Fluxo de clientes

Pela porta nova em `restaurant.api`: comandas abertas no período, soma de `guest_count`,
e origem (mesa × cartão de self-service).

**Limite honesto:** `guest_count` é **opcional** na comanda. Se o garçom não informar, a
pessoa não é contada. Então "fluxo de clientes por pessoa" é um número **parcial** até a
operação pegar o hábito, e o resumo tem de dizer isso em vez de fingir precisão — algo como
"412 pessoas em 180 de 213 comandas informadas".

### As frases que o sistema consegue afirmar

| Frase | Conta |
|---|---|
| Lucro ou prejuízo do período | receita de competência − despesa de competência |
| Variação contra o período anterior | (atual − anterior) ÷ anterior |
| Fluxo de clientes e ticket médio | soma de `guest_count`; receita ÷ pessoas |
| Peso de cada categoria na receita | despesa da categoria ÷ receita |
| Projeção de caixa | saldo + a receber − a pagar, por vencimento |
| Melhor e pior dia da semana | receita agrupada por dia da semana |
| Contas vencendo | despesas não pagas por vencimento |

### Fechamento do dia

Sem congelar o dia, um estorno lançado na semana seguinte muda o número de terça retroativamente.
**Ponto em aberto:** o dia é congelado num `DailyClose` (número histórico estável, e o estorno
tardio aparece como ajuste do dia em que foi feito), ou tudo é calculado ao vivo sempre
(número sempre "correto", mas o resultado de ontem nunca para quieto)?

---

## Nomes para aprovar — o glossário exige

O `CLAUDE.md` manda perguntar antes de nomear. Proposta:

| Português | Código |
|---|---|
| Saída / despesa | `Expense` (tabela `expense`) |
| Categoria da despesa | `ExpenseCategory` |
| Data de competência | `accrualDate` |
| Conta a pagar | despesa com `paidAt` nulo; consulta `payables` |
| Vencimento | `dueDate` |
| Fornecedor | `supplierName` (texto no v1) |
| Resumo financeiro | `FinancialSummary` |
| Resultado do período | `PeriodResult` |
| Fluxo de caixa | `CashFlow` |
| Fluxo de clientes | `GuestFlow` |
| Fechamento do dia | `DailyClose` |
| Receita | `Revenue` |

Nomes técnicos, fora do glossário: `FinanceService`, `ExpenseController`,
`FinancialSummaryController`, `RestaurantActivity` (a porta nova em `restaurant.api`).

---

## O que fica fora, e precisa ser dito

- **Custo de produto (CMV).** `menu_item` **não tem campo de custo**. Sem isso não existe
  margem por prato, só resultado do período. Pôr custo no item é task própria e muda o
  cardápio.
- **Folha de pagamento de verdade.** Encargo, férias, 13º, INSS: outro produto. Aqui o
  pagamento de funcionário é uma **categoria de despesa** apontando para o `User`.
- **Cadastro de fornecedor**, conciliação bancária, nota fiscal de entrada, centro de custo,
  regime tributário. Nada disso no v1.
- **Contas a receber do hotel** só existem quando o hotel existir.

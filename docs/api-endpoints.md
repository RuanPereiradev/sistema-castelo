# Endpoints da API

> **Gerado** por `scripts/generate-api-endpoints.py` a partir dos controllers.
> Não edite à mão: rode o script. O CI falha se este arquivo estiver desatualizado.

Este arquivo diz **que rotas existem e quem acessa**. O formato exato do corpo e da
resposta está na classe citada em cada linha, no mesmo pacote `web/` do controller,
e o comportamento executável está no arquivo `.http` do recurso em `http/`.
Tipo de front se escreve a partir do `*Response.java`, nunca daqui.

Rotas públicas, sem token: `/api/auth/login`, `/api/auth/refresh`, `/actuator/health`, `/public/**`.

## billing

### CashDrawerSessionController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/billing/cash-sessions` | ADMIN, FRONT_DESK | `OpenCashDrawerSessionRequest` | `CashDrawerSessionResponse` | `billing/src/main/java/br/com/castel/billing/web/CashDrawerSessionController.java:41` |
| GET | `/api/billing/cash-sessions/current` | ADMIN, FRONT_DESK | — | `CashDrawerSessionResponse` | `billing/src/main/java/br/com/castel/billing/web/CashDrawerSessionController.java:49` |
| GET | `/api/billing/cash-sessions/{sessionId}` | ADMIN, FRONT_DESK | — | `CashDrawerSessionResponse` | `billing/src/main/java/br/com/castel/billing/web/CashDrawerSessionController.java:54` |
| POST | `/api/billing/cash-sessions/{sessionId}/drops` | ADMIN, FRONT_DESK | `CashMovementRequest` | `CashDrawerSessionResponse` | `billing/src/main/java/br/com/castel/billing/web/CashDrawerSessionController.java:60` |
| POST | `/api/billing/cash-sessions/{sessionId}/supplies` | ADMIN, FRONT_DESK | `CashMovementRequest` | `CashDrawerSessionResponse` | `billing/src/main/java/br/com/castel/billing/web/CashDrawerSessionController.java:76` |
| POST | `/api/billing/cash-sessions/{sessionId}/close` | ADMIN, FRONT_DESK | `CloseCashDrawerSessionRequest` | `CashDrawerSessionResponse` | `billing/src/main/java/br/com/castel/billing/web/CashDrawerSessionController.java:92` |

### DevFolioController · perfil `dev`

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/billing/dev/folios` | ADMIN | `DevOpenFolioRequest` | `DevFolioResponse` | `billing/src/main/java/br/com/castel/billing/web/DevFolioController.java:49` |
| POST | `/api/billing/dev/folios/{folioId}/charges` | ADMIN | `DevPostChargeRequest` | `DevFolioResponse` | `billing/src/main/java/br/com/castel/billing/web/DevFolioController.java:62` |

### FolioController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| GET | `/api/billing/folios/{folioId}` | ADMIN, FRONT_DESK | — | `FolioResponse` | `billing/src/main/java/br/com/castel/billing/web/FolioController.java:45` |
| GET | `/api/billing/folios` | ADMIN, FRONT_DESK | `?referenceCode` | `FolioResponse` | `billing/src/main/java/br/com/castel/billing/web/FolioController.java:51` |
| POST | `/api/billing/folios/{folioId}/payments` | ADMIN, FRONT_DESK | `PaymentRequest · header Idempotency-Key` | `ReceivedPaymentResponse` | `billing/src/main/java/br/com/castel/billing/web/FolioController.java:61` |
| POST | `/api/billing/folios/{folioId}/payments/{paymentId}/refund` | ADMIN | `ReasonRequest` | `FolioResponse` | `billing/src/main/java/br/com/castel/billing/web/FolioController.java:71` |
| POST | `/api/billing/folios/{folioId}/adjustments` | ADMIN | `AdjustmentRequest` | `FolioResponse` | `billing/src/main/java/br/com/castel/billing/web/FolioController.java:81` |
| POST | `/api/billing/folios/{folioId}/charges/{chargeId}/reversal` | ADMIN, FRONT_DESK | `ReasonRequest` | `FolioResponse` | `billing/src/main/java/br/com/castel/billing/web/FolioController.java:90` |
| POST | `/api/billing/folios/{folioId}/close` | ADMIN, FRONT_DESK | — | `FolioResponse` | `billing/src/main/java/br/com/castel/billing/web/FolioController.java:100` |

## finance

### ExpenseController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/finance/expenses` | ADMIN | `ExpenseRequest · header Idempotency-Key` | `ExpenseResponse` | `finance/src/main/java/br/com/castel/finance/web/ExpenseController.java:53` |
| POST | `/api/finance/expenses/{expenseId}/payment` | ADMIN | `ExpensePaymentRequest · header Idempotency-Key` | `ExpenseResponse` | `finance/src/main/java/br/com/castel/finance/web/ExpenseController.java:72` |
| POST | `/api/finance/expenses/{expenseId}/cancel` | ADMIN | `ExpenseCancellationRequest` | `ExpenseResponse` | `finance/src/main/java/br/com/castel/finance/web/ExpenseController.java:81` |
| GET | `/api/finance/expenses/{expenseId}` | ADMIN | — | `ExpenseResponse` | `finance/src/main/java/br/com/castel/finance/web/ExpenseController.java:87` |
| GET | `/api/finance/expenses` | ADMIN | `?from ?to ?by` | `ExpenseListResponse` | `finance/src/main/java/br/com/castel/finance/web/ExpenseController.java:97` |

### PayableController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| GET | `/api/finance/payables` | ADMIN | `?until` | `ExpenseListResponse` | `finance/src/main/java/br/com/castel/finance/web/PayableController.java:38` |

## identity

### AuthController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/auth/login` | público | `LoginRequest` | `LoginResponse` | `identity/src/main/java/br/com/castel/identity/web/AuthController.java:33` |
| POST | `/api/auth/refresh` | público | `RefreshRequest` | `RefreshResponse` | `identity/src/main/java/br/com/castel/identity/web/AuthController.java:44` |
| POST | `/api/auth/logout` | autenticado | — | — | `identity/src/main/java/br/com/castel/identity/web/AuthController.java:51` |
| GET | `/api/auth/me` | autenticado | — | `MeResponse` | `identity/src/main/java/br/com/castel/identity/web/AuthController.java:57` |

### UserAdministrationController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| GET | `/api/admin/users` | ADMIN | — | `List<UserResponse>` | `identity/src/main/java/br/com/castel/identity/web/UserAdministrationController.java:21` |

## restaurant

### DiningTableController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/restaurant/dining-tables` | ADMIN | `DiningTableRequest` | `DiningTableResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/DiningTableController.java:39` |
| GET | `/api/restaurant/dining-tables` | `hasRole('ADMIN') or (hasRole('WAITER') and !#includeInactive)` | `?includeInactive` | `List<DiningTableResponse>` | `restaurant/src/main/java/br/com/castel/restaurant/web/DiningTableController.java:47` |
| GET | `/api/restaurant/dining-tables/{diningTableId}` | ADMIN, WAITER | — | `DiningTableResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/DiningTableController.java:55` |
| PUT | `/api/restaurant/dining-tables/{diningTableId}` | ADMIN | `DiningTableRequest` | `DiningTableResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/DiningTableController.java:62` |
| POST | `/api/restaurant/dining-tables/{diningTableId}/deactivate` | ADMIN | — | `DiningTableResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/DiningTableController.java:69` |
| POST | `/api/restaurant/dining-tables/{diningTableId}/activate` | ADMIN | — | `DiningTableResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/DiningTableController.java:74` |

### KitchenDisplayController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| GET | `/api/kitchen/queue` | ADMIN, KITCHEN | `?station` | `KitchenQueueResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/KitchenDisplayController.java:37` |
| POST | `/api/kitchen/items/{itemId}/start` | ADMIN, KITCHEN | — | `KitchenTicketResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/KitchenDisplayController.java:44` |
| POST | `/api/kitchen/items/{itemId}/ready` | ADMIN, KITCHEN | — | `KitchenTicketResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/KitchenDisplayController.java:49` |
| POST | `/api/kitchen/items/{itemId}/undo` | ADMIN, KITCHEN | — | `KitchenTicketResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/KitchenDisplayController.java:54` |

### MenuAdministrationController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/restaurant/menu-categories` | ADMIN | `CreateMenuCategoryRequest` | `MenuCategoryResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:73` |
| GET | `/api/restaurant/menu-categories` | ADMIN | — | `List<MenuCategoryResponse>` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:79` |
| POST | `/api/restaurant/menu-items` | ADMIN | `CreateMenuItemRequest` | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:86` |
| GET | `/api/restaurant/menu-items` | ADMIN | — | `List<MenuItemResponse>` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:100` |
| GET | `/api/restaurant/menu-items/{menuItemId}` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:106` |
| PATCH | `/api/restaurant/menu-items/{menuItemId}/price` | ADMIN | `ChangePriceRequest` | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:111` |
| POST | `/api/restaurant/menu-items/{menuItemId}/unavailable` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:117` |
| POST | `/api/restaurant/menu-items/{menuItemId}/available` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:122` |
| POST | `/api/restaurant/menu-items/{menuItemId}/availability-windows` | ADMIN | `AvailabilityWindowRequest` | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:127` |
| POST | `/api/restaurant/menu-items/{menuItemId}/variants` | ADMIN | `MenuItemVariantRequest` | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:141` |
| PATCH | `/api/restaurant/menu-items/{menuItemId}/variants/{variantId}` | ADMIN | `MenuItemVariantRequest` | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:150` |
| POST | `/api/restaurant/menu-items/{menuItemId}/variants/{variantId}/unavailable` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:163` |
| POST | `/api/restaurant/menu-items/{menuItemId}/variants/{variantId}/available` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:170` |
| POST | `/api/restaurant/menu-items/{menuItemId}/variants/{variantId}/deactivate` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:177` |
| POST | `/api/restaurant/menu-items/{menuItemId}/variants/{variantId}/activate` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:184` |
| PUT | `/api/restaurant/menu-items/{menuItemId}/modifiers/{modifierId}` | ADMIN | `OfferModifierRequest` | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:194` |
| DELETE | `/api/restaurant/menu-items/{menuItemId}/modifiers/{modifierId}` | ADMIN | — | `MenuItemResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/MenuAdministrationController.java:203` |

### ModifierAdministrationController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/restaurant/modifiers` | ADMIN | `ModifierRequest` | `ModifierResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/ModifierAdministrationController.java:37` |
| GET | `/api/restaurant/modifiers` | ADMIN | — | `List<ModifierResponse>` | `restaurant/src/main/java/br/com/castel/restaurant/web/ModifierAdministrationController.java:43` |
| PATCH | `/api/restaurant/modifiers/{modifierId}` | ADMIN | `ModifierRequest` | `ModifierResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/ModifierAdministrationController.java:49` |
| POST | `/api/restaurant/modifiers/{modifierId}/deactivate` | ADMIN | — | `ModifierResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/ModifierAdministrationController.java:57` |
| POST | `/api/restaurant/modifiers/{modifierId}/activate` | ADMIN | — | `ModifierResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/ModifierAdministrationController.java:62` |

### PublicMenuController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| GET | `/public/menu` | público | — | `PublicMenuResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/PublicMenuController.java:55` |

### TabClosingController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| PUT | `/api/restaurant/tabs/{tabId}/service-charge` | ADMIN, WAITER | `ServiceChargeRequest` | `TabBillResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:51` |
| PUT | `/api/restaurant/tabs/{tabId}/items/{itemId}/service-charge` | ADMIN, WAITER | `ServiceChargeRequest` | `TabBillResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:60` |
| PUT | `/api/restaurant/tabs/{tabId}/guest-count` | ADMIN, WAITER | `GuestCountRequest` | `TabBillResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:73` |
| PUT | `/api/restaurant/tabs/{tabId}/split-groups` | ADMIN, WAITER | `SplitGroupsRequest` | `TabBillResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:80` |
| GET | `/api/restaurant/tabs/{tabId}/bill` | ADMIN, WAITER | `?parts ?splitGroup` | `TabBillResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:93` |
| POST | `/api/restaurant/tabs/{tabId}/closing` | ADMIN, WAITER | — | `TabBillResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:101` |
| POST | `/api/restaurant/tabs/{tabId}/payments` | ADMIN, WAITER | `TabPaymentRequest · header Idempotency-Key` | `TabPaymentResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:106` |
| POST | `/api/restaurant/tabs/{tabId}/reopen` | ADMIN, WAITER | `ReopeningRequest` | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:116` |
| POST | `/api/restaurant/tabs/{tabId}/close` | ADMIN, WAITER | — | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabClosingController.java:122` |

### TabController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/restaurant/tabs` | ADMIN, WAITER | `OpenTabRequest` | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabController.java:57` |
| GET | `/api/restaurant/tabs` | ADMIN, WAITER | `?diningTableId ?cardNumber` | `List<TabSummaryResponse>` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabController.java:68` |
| GET | `/api/restaurant/tabs/{tabId}` | ADMIN, WAITER | — | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabController.java:83` |
| POST | `/api/restaurant/tabs/{tabId}/items` | ADMIN, WAITER | `AddTabItemRequest` | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabController.java:89` |
| POST | `/api/restaurant/tabs/{tabId}/items/{itemId}/cancel` | ADMIN, WAITER | `CancellationRequest` | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabController.java:96` |
| POST | `/api/restaurant/tabs/{tabId}/cancel` | ADMIN, WAITER | `CancellationRequest` | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabController.java:105` |

### TabItemDeliveryController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/restaurant/tabs/{tabId}/items/{itemId}/deliver` | ADMIN, WAITER | — | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabItemDeliveryController.java:36` |

### TabTransferController

| Verbo | Rota | Acesso | Corpo / parâmetros | Resposta | Local |
|---|---|---|---|---|---|
| POST | `/api/restaurant/tabs/{tabId}/transfer` | ADMIN, WAITER, FRONT_DESK | `TabTransferRequest` | `TabTransferResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabTransferController.java:57` |
| POST | `/api/restaurant/tabs/{tabId}/merge` | ADMIN, WAITER, FRONT_DESK | `TabMergeRequest` | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabTransferController.java:68` |
| POST | `/api/restaurant/tabs/{tabId}/move` | ADMIN, WAITER, FRONT_DESK | `TabMoveRequest` | `TabResponse` | `restaurant/src/main/java/br/com/castel/restaurant/web/TabTransferController.java:78` |

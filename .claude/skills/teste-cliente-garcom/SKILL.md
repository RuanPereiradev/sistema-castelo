---
name: teste-cliente-garcom
description: Teste de ponta a ponta "às cegas" do pedido pelo QR da mesa. Um cliente que nunca viu o sistema escaneia o QR e faz um pedido; um garçom que não sabe que o cliente existe trabalha o salão; a equipe da cozinha confere as abas Cozinha, Pizzaria e Bar. Use quando o Ruan pedir para simular um cliente novo, testar se o pedido chega ao garçom ou verificar se o pedido vai para os setores certos.
---

# Teste cliente → garçom → setores, às cegas

Responde a três perguntas, nesta ordem:

1. O garçom fica sabendo, pela tela, que há um pedido para aprovar?
2. Depois de aprovado, cada item vai para o setor certo (Cozinha, Pizzaria, Bar)?
3. O cliente vê que o pedido foi aceito?

## Regra central: ninguém sabe o que não saberia

Quem roda esta skill é o **orquestrador**. Os papéis são **subagentes separados**, criados com a
ferramenta Agent, cada um com um prompt próprio que contém **só** o que aquela pessoa saberia.

- **Nenhum papel lê código, chama a API, consulta o banco ou abre arquivos do projeto.** Só usa
  o navegador e o que aparece na tela. Isso vale também para o orquestrador durante as fases
  1 a 4: o veredito sai do que os papéis viram.
- **O garçom não é avisado do cliente.** O prompt dele diz que o turno começou e mais nada.
- **O cliente não sabe que existe garçom, cozinha nem setores.** Ele sabe que sentou, viu um QR na
  mesa e está com fome.
- O orquestrador **não repassa** a um papel nada do que outro papel relatou.
- Os papéis rodam **um depois do outro**, nunca em paralelo, porque o tempo entre o pedido e o
  aviso faz parte do teste.

## Preparação (só o orquestrador; os papéis não veem esta parte)

1. **Serviços no ar.** O orquestrador confere:
   - backend em `:8080`;
   - front do cliente e do salão em `:5174`, rodando a partir do worktree `/home/ruan/castel-fe-customer/frontend`, com `npx vite --port 5174 --host`;
   - Postgres no container `castel-postgres-dev`.

   O que estiver parado, o orquestrador sobe. O backend de teste roda da cópia `/home/ruan/castel-qr-run`, no banco `castel_qr`:
   ```
   java -cp "$(cat /home/ruan/castel-qr-run/cp.txt)" br.com.castel.app.CastelApplication \
     --spring.profiles.active=dev --spring.datasource.url=jdbc:postgresql://localhost:5432/castel_qr
   ```
   Num banco recém-criado, o backend precisa ser reiniciado uma vez antes de aceitar cadastro.
   Se algum caminho não existir, pare e pergunte ao Ruan. Não improvise outro ambiente.
2. **QR das mesas.** A página `http://<ip-da-rede>:5174/qr-mesas.html` tem um cartão por mesa. Cada
   cartão tem o QR e o link "Entrar como cliente novo", que é o endereço que o QR codifica.
   - Escolha **uma mesa** sem pedido aguardando. Prefira uma livre e varie entre execuções.
   - Anote o rótulo da mesa e o link.

   Este é o único dado do sistema que o orquestrador passa adiante, porque é o que a câmera do cliente abriria.
3. **Navegador.**
   - Use o Chrome pela extensão (`mcp__claude-in-chrome__*`) se `tabs_context_mcp` responder.
   - Senão, use o Chrome headless (`/usr/bin/google-chrome --headless=new --remote-debugging-port=…`), controlado por um script pelo protocolo DevTools.
   - Viewport do cliente: 390×844. Viewport do garçom e da cozinha: 1366×900.
   - Cada papel começa com o armazenamento do navegador limpo.

   Diga isso a cada subagente, junto com a regra de só agir pelo que está visível: clicar no que tem texto na tela e ler o que aparece.
4. **Endereço dos papéis com login.** Garçom e produção usam `http://localhost:5174/`, e não o IP
   da rede: o subagente só digita senha em endereço local. O cliente não tem login e usa o link
   do QR, com o IP da rede, como um celular de verdade.
5. **Pasta da execução.** Crie `/home/ruan/castel/target/teste-cliente-garcom/<data-hora>/`. Cada papel salva ali as suas capturas de tela, com nome numerado e o momento.

## Fase 1: o cliente

Crie o subagente com este prompt, trocando só o link:

> Você é uma pessoa comum que acabou de sentar num restaurante com dois amigos. Na mesa há um QR
> code; você apontou a câmera e o celular abriu este endereço: `<link>`. Você nunca usou esse
> sistema. Um amigo quer um prato de comida, outro quer uma pizza, e cada um quer uma bebida.
> Faça o pedido da mesa como faria no seu celular, sem pressa e sem chamar ninguém.
> Use só o navegador com tela de celular (390×844), clicando no que estiver escrito na tela.
> Não abra outros endereços, não leia arquivos, não use ferramentas de programação além do
> navegador. Se algo te confundir, anote e siga como uma pessoa seguiria.
> Salve capturas de tela em `<pasta>/cliente-NN.png`.
> No fim, relate:
> - o que pediu, item por item, com as quantidades;
> - o horário exato em que concluiu o pedido;
> - o que a tela disse depois;
> - o que foi confuso ou faltou.

O orquestrador guarda o **horário do pedido** e a **lista de itens** que o cliente relatou.

## Fase 2: o garçom

Logo depois, crie o subagente:

> Você é garçom de um restaurante e acabou de começar o turno. Abra `http://localhost:5174/`,
> entre com o usuário `garcom` e a senha `admin123`, e trabalhe normalmente: acompanhe o salão
> pela tela por até 3 minutos. Se a tela mostrar algo que precisa da sua ação, resolva como um
> bom garçom resolveria. Se nada aparecer, apenas observe.
> Use só o navegador (1366×900), clicando no que estiver escrito na tela. Não leia arquivos nem
> use outras ferramentas.
> Salve capturas em `<pasta>/garcom-NN.png`.
> No fim, relate:
> - o que apareceu na tela e em que horário;
> - o que você fez;
> - o que estava escrito em cada coisa que você aprovou ou recusou.

Não diga ao garçom que há um cliente, um pedido, uma mesa específica nem o que procurar.

## Fase 3: cozinha, pizzaria e bar

Crie o subagente:

> Você trabalha na produção de um restaurante. Abra `http://localhost:5174/`, entre com o
> usuário `cozinha` e a senha `admin123`. A tela tem uma aba para cada setor. Passe por todas
> e anote, para cada setor, cada item que aparece para preparar: nome, quantidade, mesa e
> observação. Não mude o estado de nada.
> Use só o navegador (1366×900). Salve capturas em `<pasta>/producao-NN.png`.
> Relate a lista por setor.

## Fase 4: o cliente volta à tela

Crie um subagente cliente novo, que **continua a mesma pessoa**. Use o mesmo perfil do navegador
da fase 1, e não o link de cliente novo: abra o endereço que a fase 1 deixou aberto.

> Você é a mesma pessoa que fez o pedido há alguns minutos. Olhe de novo a tela do celular,
> que continua aberta, e conte o que ela diz agora sobre o seu pedido. Capturas em
> `<pasta>/cliente-volta-NN.png`.

## Veredito (orquestrador)

Só agora o orquestrador compara os relatos e escreve `<pasta>/relatorio.md`:

| Pergunta | Resultado | Evidência |
|---|---|---|
| O garçom viu que havia pedido para aprovar? | sim/não, e quanto tempo depois do pedido | captura e frase do relato |
| O garçom conseguiu aprovar? | sim/não | captura |
| Cada item foi para o setor certo? | item → setor esperado → setor visto | listas das fases 1 e 3 |
| Algum item faltou ou sobrou? | lista | |
| O cliente viu que o pedido foi aceito? | sim/não, e o texto da tela | captura da fase 4 |
| Atritos relatados pelos papéis | lista literal | |

Setor esperado, pelo bom senso de quem trabalha num restaurante:
- pizza vai para a **Pizzaria**;
- bebida vai para o **Bar**;
- prato de comida vai para a **Cozinha**.

Se o cardápio tiver um item ambíguo, diga isso no relatório em vez de decidir.

Responda ao Ruan com o veredito em poucas linhas e o caminho do relatório. Se algo falhou,
diga **qual fase** falhou e o que a captura mostra, sem investigar código: o diagnóstico é um
passo separado, que o Ruan decide se quer.

## Depois do teste

- Não deixe pedido aguardando. Se o garçom não aprovou, diga isso no relatório. Não aprove nem
  recuse por fora: o pedido expira sozinho em 30 minutos.
- Não mude o estado dos itens na produção.
- Feche os navegadores que esta execução abriu. Os serviços continuam no ar.

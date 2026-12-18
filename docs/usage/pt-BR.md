# Biomedical Review Studio v7.1 · Guia de uso

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · [Español](es.md) · [Français](fr.md) · [Deutsch](de.md) · **Português (Brasil)**

[Baixar a ferramenta](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1.zip) · [Instalação no Codex](https://learn.chatgpt.com/docs/build-skills) · [Repositório](../../README.md) · [Guia offline](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1-guide.html)

Use esta ferramenta para revisões narrativas em biomedicina. Se você só tem um tema, comece pela seção 2. Para aprimorar um rascunho, vá à seção 3. Se já recebeu os pareceres, consulte a seção 5.

## 1. Instalação e primeiro teste

Descompacte o ZIP da versão 7.1 e coloque a pasta `biomedical-review-studio` inteira no diretório de habilidades do Codex. Para uma instalação por usuário, confirme que o arquivo `~/.agents/skills/biomedical-review-studio/SKILL.md` existe. No Windows, ~ indica a pasta do usuário. Se a ferramenta não aparecer, verifique se há duas pastas com o mesmo nome, uma dentro da outra, e reinicie o Codex.

Por padrão, a conversa começa em chinês. A edição mantém o idioma do original. Novos manuscritos são escritos em inglês, exceto se você indicar outro idioma. É possível escolher idiomas diferentes para o texto e as notas. Copie a instrução desejada para o Codex.

Envie as duas instruções abaixo, na ordem, na mesma conversa. Os dados são fictícios. Não é preciso anexar arquivos nem acessar a internet.

### Comparar resultados

```text
$biomedical-review-studio
Use apenas estes dados simulados e escreva duas frases de resultados em português do
Brasil, mantendo os marcadores das fontes.
[A] Em janeiro, 12 pessoas enviaram 60 registros de pressão arterial medida em casa.
[B] Em fevereiro, 18 pessoas enviaram 90 registros.
Compare o total e a média de registros por pessoa que enviou dados.
```

> O total subiu de 60 para 90. A média foi de 5 registros por pessoa nos dois meses.

### Corrigir um dado

```text
$biomedical-review-studio
Correção da fonte simulada [B]. Em fevereiro, 15 pessoas enviaram os mesmos 90
registros.
Reescreva as duas frases em português do Brasil e mantenha o que continua válido. Não
acrescente valores de pressão arterial.
```

> A média de fevereiro passa a 6 registros por pessoa e o total continua em 90. As pessoas podem variar entre os meses. Os valores de pressão arterial não foram informados.

## 2. Do tema ao texto

Substitua o tema pelo seu. Compare os enfoques e use a pergunta escolhida na instrução seguinte. A busca online depende das ferramentas disponíveis e do acesso às fontes.

### Escolher a pergunta

```text
$biomedical-review-studio
Planeje uma revisão narrativa em português do Brasil sobre monitoramento da pressão
arterial em casa para profissionais da atenção primária.
Compare duas perguntas. Quem continua registrando as medidas ao longo do tempo? Receber
orientações sobre os resultados melhora o controle da pressão arterial?
Para cada pergunta, indique as comparações necessárias, as estratégias de busca em
inglês e um achado que mudaria a interpretação. Ainda não escreva o texto.
```

### Pesquisar e planejar

```text
$biomedical-review-studio
Pesquise online como o retorno sobre as medições domiciliares pode afetar o controle da
pressão arterial. Compare revisões recentes e estudos originais, priorizando o mesmo
protocolo de medição com diferentes formas de retorno.
Apresente em português do Brasil as fontes, os trechos lidos, os resultados divergentes
e a estrutura revisada. Sem acesso à internet, apresente apenas o plano de busca.
```

### Redigir uma seção

```text
$biomedical-review-studio
Use somente os artigos anexados e escreva uma seção em português do Brasil para a
atenção primária comparando formas de comunicar os resultados.
Diferencie a frequência dos registros do controle da pressão arterial. Explique como os
resultados se relacionam. Cite a fonte junto à afirmação. Liste as lacunas após o texto.
```

## 3. Revisar, traduzir e atualizar

Anexe o trecho e suas referências. A revisão de estilo preserva o sentido, a organização e as limitações relevantes. Para uma revisão mais restrita, peça apenas correções de ortografia e pontuação.

### Revisar sem ampliar

```text
$biomedical-review-studio
Aprimore a seção 6.2 anexada no idioma original. Conecte os achados relacionados e reúna
as ressalvas repetidas.
Mantenha números, citações e condições que afetem a interpretação. Entregue somente o
texto revisado.
```

### Traduzir

```text
$biomedical-review-studio
Traduza a seção anexada para o inglês acadêmico. Preserve os parágrafos, as unidades, as
negações, as citações e o grau de incerteza.
Após a tradução, explique os termos ambíguos em uma nota separada em português do
Brasil.
```

### Incorporar novas evidências

```text
$biomedical-review-studio
Leia o novo artigo junto com o rascunho. Mantenha a extensão, preserve as comparações
úteis e retire as explicações que perderam sustentação.
Confira título, resumo, legendas e conclusão. Mantenha o idioma do manuscrito e explique
à parte, em português do Brasil, qual achado mudou a interpretação.
```

## 4. Verificar citações e figuras

Inclua o manuscrito, a lista de referências e os artigos disponíveis. Para examinar figuras, envie os originais e as legendas. Depois de identificar a publicação, verifique quais afirmações ela sustenta.

### Conferir uma citação

```text
$biomedical-review-studio
Confira as citações da seção 3 anexada, frase por frase. Verifique separadamente a
identidade da publicação, eventuais correções ou retratações e o apoio à afirmação.
Liste em português do Brasil a frase, a localização na fonte, a avaliação e a sugestão
de ajuste. Diferencie resumo consultado, texto completo indisponível e falha na
consulta. Marque falhas na numeração e citações pendentes.
```

### Revisar uma figura

```text
$biomedical-review-studio
Compare cada seta da figura 2 com a legenda e o manuscrito. Identifique associações
representadas como efeitos causais.
Indique a fonte e uma correção concreta para cada caso em português do Brasil. Se apenas
a legenda estiver legível, informe o alcance da verificação.
```

## 5. Avaliação simulada e resposta à revista

Compartilhe apenas materiais autorizados e remova dados que identifiquem pacientes. A simulação não substitui a revisão por pares da revista. Para uma revisão real, anexe a decisão editorial, os pareceres originais e uma versão do manuscrito em que os trechos possam ser localizados com precisão.

### Pedir uma avaliação simulada

```text
$biomedical-review-studio
Peça a quatro pareceristas virtuais que avaliem de forma independente a mesma versão do
manuscrito com figuras, tabelas e referências.
Distribua os temas entre originalidade, evidências e métodos, mecanismos e
aplicabilidade, argumentação e redação. Apresente em português do Brasil os pareceres
individuais, as divergências e as prioridades. Não altere o texto.
Se não for possível separar os contextos, indique que um único modelo fez uma avaliação
preliminar sob quatro perspectivas.
```

### Responder aos pareceristas

```text
$biomedical-review-studio
Revise o manuscrito em inglês segundo a decisão editorial e os pareceres anexados.
Confira cada mudança e prepare uma carta separada em inglês com respostas ponto a ponto.
Preserve a numeração original e cite literalmente as alterações, indicando onde estão.
Se as linhas variarem, use o título da seção e o início do parágrafo.
Liste à parte, em português do Brasil, as pendências e as razões de discordância para os
autores. Não declare alterações que não tenham sido feitas.
```

---

Antes da submissão, confira os números principais, as fontes e as normas da revista. Um texto com citações pendentes continua sendo um rascunho. Revisões sistemáticas e metanálises exigem métodos próprios de busca, seleção e síntese.

---

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · [Español](es.md) · [Français](fr.md) · [Deutsch](de.md) · **Português (Brasil)**

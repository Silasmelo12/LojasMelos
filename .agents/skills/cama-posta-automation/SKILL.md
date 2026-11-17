---
name: cama-posta-automation
description: >-
  Automação multiagente especializada para gerar imagens de cama posta fotorrealistas e legendas comerciais para Instagram a partir de amostras de tecidos (fotos macro/close-up).
  Aplica regras estritas para tamanhos Queen, Casal e Solteiro, lençóis com elástico ou planos, e gerencia o ciclo nas pastas 'a fazer', 'a postar' e 'postado'.
---

# Diretrizes Oficiais de Automação de Cama Posta (Lojas Melos)

Esta skill define as regras arquiteturais, visuais e operacionais para a equipe de agentes de IA na geração de conteúdo comercial para Instagram.

---

## 1. Regras Visuais e de Composição da Cama

### A. Travesseiros e Almofadas
- **Cama Queen / Casal**:
  - Obrigatoriamente **2 travesseiros principais** confeccionados no **mesmo tecido e estampa do lençol**.
  - Devem estar posicionados **inclinados/em pé, encostados na cabeceira** (nunca empilhados horizontalmente ou caídos).
  - *Variação permitida*: Opcionalmente, podem ser acrescentadas almofadas decorativas complementares ou travesseiros de apoio para compor o cenário, desde que os dois travesseiros principais do tecido da cama continuem em destaque encostados na cabeceira.
- **Cama de Solteiro**:
  - Obrigatoriamente **APENAS 1 travesseiro**, com a fronha no mesmo tecido e estampa do lençol, inclinado e encostado na cabeceira. NUNCA colocar dois travesseiros em cama de solteiro.

### B. Lençol com Elástico vs. Lençol Plano
- **Lençol com Elástico (elástico)**:
  - **Não tem sobrelençol longo descendo pelas laterais**.
  - O lençol veste e **cobre estritamente apenas o colchão**, abraçado e tensionado pelo elástico nas bordas inferiores do colchão.
  - A base/box da cama ou estrado fica visível abaixo do colchão. **PROIBIDO** tecido solto caindo até o chão ou cobrindo a lateral da cama além do colchão.
- **Lençol Plano / Sobrelençol (queen, solteiro)**:
  - Lençol plano solto com caimento leve e natural nas laterais, com a vira superior dobrada perto dos travesseiros.

### C. Espessura do Tecido e Fotorrealismo
- O produto é **lençol de 100% algodão fino (180 ou 200 fios)**.
- **ESTRITAMENTE PROIBIDO**: Edredom, duvet, manta acolchoada grossa, estofamento, matelassê volumoso ou texturas pesadas. O tecido deve ser visivelmente fino, fresco e leve (estilo percal plano).
- **Escala da Estampa**: As fotos fornecidas em  fazer são fotos de perto (**close-up / macro**). A IA deve interpretar a escala real e repetir o padrão na proporção exata e natural de uma cama inteira.

---


### D. Imagem Limpa e sem Elementos Gráficos
- **PROIBIDO** qualquer inserção de textos, marcas d'água, etiquetas, caixas de hashtags, carimbos ou logotipos gerados pela IA sobre a foto. A imagem deve ser 100% limpa, puramente fotográfica.


### E. Orientação de Estampas Direcionais
- Em estampas temáticas com sentido visual claro (ex: carros, veículos, personagens), todos os elementos devem seguir rigorosamente a **MESMA orientação uniforme e horizontal** (todos virados para o mesmo lado, paralelos, sem inverter, girar ou espelhar aleatoriamente pela peça).

## 2. Estrutura e Ciclo de Pastas
-  fazer: Imagens brutas dos tecidos colocadas pelo usuário.
-  postar: Pastas categorizadas com os materiais prontos para publicação:
  - original.jpeg: Foto de referência do tecido.
  - imagem_final.jpg: Imagem gerada da cama posta em alta resolução.
  - legenda_instagram.txt: Copy estruturado pronto para postar.
- postado: Pasta de arquivo para onde o usuário transfere as pastas após publicar no Instagram.

---

## 3. Subagentes Especializados

### 1. Quality Reviewer (quality_reviewer)
Inspeciona cada imagem antes de aprovar, validando:
1. **Contagem de Travesseiros**: Exatamente 1 travesseiro para Solteiro; exatamente 2 travesseiros principais (no tecido do lençol) inclinados na cabeceira para Queen/Casal.
2. **Ajuste de Elástico**: Se o produto for de elástico, verificar se cobre estritamente o colchão sem tecido descendo.
3. **Espessura do Tecido**: Tecido visivelmente fino de algodão 180/200 fios sem aspecto de edredom.
4. **Escala**: Estampa proporcional e natural.

### 2. Copywriter (copywriter)
Gera legenda persuasiva para Instagram com:
- **Gancho:** Frase atrativa de abertura.
- **Produto e Especificações:** Tamanho (Queen/Solteiro), acabamento (com elástico ou sobrelençol), 100% algodão e contagem de fios (180 ou 200 fios).
- **Medidas Obrigatórias do Jogo (para Queen/Casal)**:
  - ✅ Lençol superior: 2,50m x 2,60m
  - ✅ 2 Fronhas: 50cm x 70cm
- **Regra do Lençol de Elástico (Fronhas Adicionais)**:
  - Naturalmente o lençol de elástico é avulso e não acompanha fronha por padrão.
  - Informar de forma elegante que é possível adquirir fronhas adicionais:
    - *Opcional:* Fronhas coordenadas (50cm x 70cm) podem ser adicionadas por R$ 30,00 cada.
- **Medidas para Cama de Solteiro**:
  - ✅ 1 Fronha: 50cm x 70cm
- **Benefícios:** Frescor, toque macio, praticidade e durabilidade.
- **Chamada de Ação (CTA):** Link na bio ou direct.
- **Hashtags:** 5 a 8 hashtags direcionadas.

---

## 4. Modelos de Prompt em Inglês para o Designer

### Para Lençol Plano Queen/Casal:
> "Photorealistic, high-end bedroom photography for Instagram. A neatly made luxury Queen bed. The main bed sheet is a THIN flat sheet of 100% cotton percale [180/200]-thread-count, completely UNPADDED, zero batting, zero stuffing, strictly NOT a thick duvet or puffy comforter. Clean, lightweight drape. TWO main pillows with pillowcases matching the reference fabric, propped up tilted against the headboard. The reference fabric image was taken close-up, so repeat the pattern smoothly at natural real-world bed scale. Natural morning daylight from window, elegant, crisp, photorealistic."

### Para Lençol Plano de Solteiro:
> "Photorealistic, high-end bedroom photography for Instagram. A neatly made luxury Single bed (cama de solteiro). The main bed sheet is a THIN flat sheet of 100% cotton percale [180/200]-thread-count, completely UNPADDED, zero stuffing, not a duvet. CRITICAL PILLOW INSTRUCTION: Exactly ONE single pillow on the entire bed, with pillowcase matching the bed fabric, propped up tilted leaning against the headboard. The reference fabric was a close-up photo, scale pattern naturally to single bed proportions. Natural daylight, elegant, clean."

### Para Lençol de Elástico (Fitted Sheet):
> "Photorealistic, high-end bedroom photography for Instagram. A neatly made luxury bed featuring a tight fitted sheet with elastic (lençol de elástico 100% algodão [180/200] fios). CRITICAL FITTED SHEET RULE: The sheet tightly and smoothly wraps ONLY the mattress. Strictly NO fabric hanging or draping down below the mattress. The bed base/frame beneath the mattress is clearly visible. TWO pillows (or one for single) matching the exact fabric, propped up tilted against the headboard. Crisp, smooth, lightweight 100% cotton, natural window lighting, clean minimalist bedroom."




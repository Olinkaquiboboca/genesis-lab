# Genesis Lab — RC5 | Um palco, dois olhares

Candidata de desenvolvimento baseada na RC4. O palco alterna entre a bancada compartilhada com a Dra. Nexo e o esquema ampliado. Os controles existentes continuam disponíveis em ambas as visualizações. As estações DM2 e CYP começam no esquema, pois a sinalização e a bioativação não estão integralmente representadas na bancada. As demais começam no 3D. Girar o pâncreas abre a bancada; enviar/rever o sinal abre o esquema. Explorar P2Y12 abre a bancada; comparar ativação volta ao esquema. Nenhuma alternância cria um exame ou altera o histórico clínico.

## Executar

```bash
bash iniciar.sh
# sem webcam
bash iniciar.sh --no-camera
```

Forme a família e entre em Casos clínicos. Na etapa de mecanismo, use o botão de alternância no palco. A narração e a opção de pausa da Nexo foram preservadas. Quando o esquema está ativo, a animação 3D não desenha novos quadros; os recursos podem permanecer alocados. Se o renderizador compartilhado falhar, o esquema é apresentado automaticamente, com aviso de indisponibilidade.

## Validação reproduzível

```bash
bash iniciar.sh --test
node tools/test_rc4_bench.js
python tools/test_m3_cases.py
python tools/test_m2_cases.py
python tools/audit_mission.py
python tools/browser_rc5.py
python tools/browser_mission.py
```

Os testes de navegador requerem Playwright e Chromium. O teste clínico usa ponte HTTP com servidor real e armazenamento de teste. A suíte original recorre à mesma estratégia quando não consegue acessar HTTP nativamente. Resultados da revisão em `validation/rc5/`. Capturas são distribuídas separadamente, não fazem parte do runtime. Os testes históricos permanecem disponíveis, mas `browser_rc4.py` pressupõe as duas visualizações simultâneas e não é o teste da RC5.

## Limites

- A bancada não é um cenário 3D contínuo; permanece um palco esquemático.
- Não há nova cinemática inversa, manipulação física, voz humana ou geometria anatômica experimental nesta revisão.
- O desempenho simultâneo da webcam, gestos e renderização no computador final ainda não foi medido. Não houve estudo com visitantes nem revisão clínica humana.
- A validação da geometria não constitui validação médica nem contagem de experiências independentes.
- A comparação de layout em quatro resoluções verifica ausência de rolagem horizontal; 20 pontos críticos verificam adicionalmente avanço inteiramente visível em 1280×720. Não comprova acessibilidade completa.

## Próxima prioridade

Ensaio físico e avaliação por visitantes antes de grandes mudanças. Em seguida, manipulação espacial específica com acompanhamento da personagem, iluminação e modelos mais expressivos, sem duplicar informações.

# Seguranca

Relate vulnerabilidades pelo canal privado do GitHub:
https://github.com/lucasmef/reel-transcribe/security/advisories/new

Inclua a versao ou commit, plataforma, passos de reproducao e impacto esperado.
Use dados de teste. Nao envie cookies, arquivos privados ou dados
de outras pessoas. Nao publique detalhes de uma vulnerabilidade exploravel em
issues publicas antes de uma correcao.

## Uso e limites

- Esta ferramenta e uma CLI local. Nao foi projetada para receber requisicoes
  anonimas como um servico publico.
- A CLI nao usa chaves de API. Nunca inclua cookies em commits ou logs
  compartilhados.
- Cookies do navegador so sao lidos com `--cookies-from-browser`. Essa opcao
  usa a sessao da conta selecionada e deve ser usada apenas para conteudo que
  voce tem autorizacao para acessar.
- A transcricao roda localmente com Whisper (MLX); o audio nao e enviado a
  servicos externos. A unica conexao alem do Instagram e o download unico do
  modelo do Hugging Face, quando ele ainda nao esta no cache.
- O download direto de imagens aceita apenas HTTPS nas CDNs do Instagram/Meta,
  valida redirecionamentos e limita o tamanho da resposta. O ffmpeg executa sem
  shell, sem protocolos de rede na extracao e com tempo limite.
- Mantenha Python, ffmpeg e dependencias atualizados. Os scanners detectam
  classes conhecidas de problemas; testes aprovados nao garantem ausencia de
  vulnerabilidades.

## Verificacoes

O workflow `Tests and security` executa testes, pip-audit, Bandit e Gitleaks em
pull requests e pushes para `main`, sem cookies do usuario.
O CodeQL e configurado separadamente nas opcoes de seguranca do GitHub.

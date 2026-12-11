# Estimativa de custos da infraestrutura

Projeto Integrador ARGOS · T44 / T50 · 09/12/2026

Estimamos **US$ 117,88 por mês** e **US$ 1.414,58 para 12 meses** para operar a infraestrutura do ARGOS continuamente. Os valores representam um cenário de planejamento em dólares, com preços públicos da AWS.

## Ambiente do ARGOS

Hospedamos o ARGOS na Lurahosting. O inventário da VPS registra **9,7 GiB de RAM** e **30,0 GB de disco**. Para dimensionar o cenário, usamos uma instância Linux com 4 vCPUs e 16 GiB de RAM, cuja capacidade cobre a memória observada, e um volume de 30 GiB.

## Cenário mensal

Calculamos o cenário com preços sob demanda da região **US East (N. Virginia), us-east-1**, 730 horas mensais e uma instância em operação contínua.

| Item | Base de cálculo | US$/mês |
| --- | --- | --- |
| Servidor Linux | EC2 t3a.xlarge · 730 h × US$ 0,1504/h | 109,79 |
| Disco | EBS gp3 · 30 GiB × US$ 0,08 por GiB-mês | 2,40 |
| IPv4 público | 1 endereço · 730 h × US$ 0,005/h | 3,65 |
| Backup | Snapshots EBS padrão · 30 GB faturáveis × US$ 0,05 por GB-mês | 1,50 |
| DNS | Route 53 · 1 zona padrão a US$ 0,50 e 100 mil consultas padrão a US$ 0,04 | 0,54 |
| Tráfego de saída | Até 100 GB/mês, considerando a franquia compartilhada disponível na conta | 0,00 |
| **Total mensal estimado** | **Soma das parcelas** | **117,88** |

## Memória de cálculo

Multiplicamos o subtotal mensal antes do arredondamento (US$ 117,882) por 12 para chegar à projeção anual de **US$ 1.414,58**. O cenário usa o subdomínio existente e prevê custo de DNS. A projeção exclui registro ou renovação do domínio principal, taxas pontuais, impostos, créditos excedentes de CPU, IPs extras e uso além das capacidades ou franquias da tabela.

## Fontes

- Inventário “Resumo da minha VPS”, 09/12/2026, e [T50](https://github.com/Argos-Exam-Monitor-System/argos-infra/issues/10).
- Tarifas públicas consultadas em 09/12/2026. [EC2 T3a](https://aws.amazon.com/ec2/instance-types/t3/) · [EBS gp3](https://docs.aws.amazon.com/prescriptive-guidance/latest/optimize-costs-microsoft-workloads/ebs-migrate-gp2-gp3.html) · [Snapshots EBS](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-archive-pricing.html) · [IPv4](https://aws.amazon.com/vpc/pricing/) · [Route 53](https://aws.amazon.com/route53/pricing/) · [Transferência de dados](https://aws.amazon.com/ec2/pricing/on-demand/).

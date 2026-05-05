# Capitaine ERP

Sistema ERP local para emissão de **NF-e modelo 55** (Simples Nacional) com integração aos marketplaces **Mercado Livre** e **Shopee**. Roda 100% na máquina do usuário, sem servidores externos, sem SaaS.

---

## O que o sistema faz

- Emite NF-e diretamente via modal (produto avulso ou do catálogo)
- Importa pedidos pagos do Mercado Livre e Shopee via botão "Sincronizar"
- Emite NF-e a partir de um pedido importado, com produto pré-sugerido
- Gera DANFE PDF após autorização da SEFAZ
- Gerencia catálogo de produtos com dados fiscais (NCM, CFOP, CSOSN)
- Armazena tokens OAuth e senhas de certificado criptografados (Fernet)
- Tema claro/escuro com persistência em `localStorage`

---

## Pré-requisitos

- Python 3.11+
- Certificado digital A1 (`.p12`) emitido para o CNPJ do emitente
- Credenciais de desenvolvedor no [Mercado Livre](https://developers.mercadolivre.com.br) e/ou [Shopee Open Platform](https://open.shopee.com) (opcional — só para integração de pedidos)

---

## Setup em 5 passos

```bash
# 1. Clone e entre na pasta
git clone <url-do-repo> capitaine && cd capitaine

# 2. Crie e ative o ambiente virtual
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure as variáveis de ambiente
cp .env.local.example .env.local
# Edite .env.local com seu SECRET_KEY, FERNET_KEY, dados fiscais e credenciais de marketplace

# 5. Inicialize o banco e crie o usuário admin
python manage.py migrate
python manage.py createsuperuser
```

Acesse em `http://localhost:8000/` após:

```bash
python manage.py runserver
```

---

## Onde colocar o certificado

Coloque o arquivo `.p12` na pasta `certs/` e configure em `.env.local`:

```env
NFE_CERTIFICADO_CAMINHO=certs/certificado.p12
NFE_CERTIFICADO_SENHA=senha_do_certificado
```

Ou faça upload diretamente pelo Admin (`/admin/fiscal/certificado/`), onde a senha é criptografada antes de salvar no banco.

---

## Como cadastrar o emitente

1. Acesse `/admin/fiscal/configfiscal/`
2. Preencha: CNPJ, Razão Social, Inscrição Estadual, endereço completo, código IBGE do município
3. Selecione o `Certificado` cadastrado
4. Defina o `ambiente`: `2 - Homologação` para testes, `1 - Produção` para uso real
5. Salve — o sistema já está pronto para emitir

---

## Como emitir uma NF-e

**Via modal (qualquer página):**
1. Clique em **+ Emitir NF-e** na topbar
2. Escolha "Produto avulso" (preencha nome, NCM, CFOP, preço) ou "Do catálogo"
3. Clique em **Emitir NF-e** — o XML é gerado, assinado e enviado à SEFAZ
4. A nota aparece em **Notas Fiscais** com status e link para DANFE PDF

**Via pedido importado:**
1. Acesse **Pedidos**, clique em **Emitir NF-e** na linha do pedido
2. Confirme o produto sugerido e a quantidade
3. Clique em **Emitir NF-e**

**Via linha de comando:**
```bash
python manage.py emitir_nfe --produto="Nome do Produto" --qtd=1
```

---

## Como conectar os marketplaces

1. Cadastre seu app em [developers.mercadolivre.com.br](https://developers.mercadolivre.com.br) e/ou [open.shopee.com](https://open.shopee.com)
2. Preencha `ML_APP_ID`, `ML_CLIENT_SECRET`, `ML_REDIRECT_URI` (e equivalentes Shopee) em `.env.local`
3. Acesse **Pedidos** e clique no botão de conexão do marketplace desejado
4. Autorize no fluxo OAuth — os tokens são salvos criptografados no banco
5. Clique em **Sincronizar** para importar pedidos pagos

---

## Stack

| Tecnologia | Versão | Uso |
|---|---|---|
| Django | 5.1.4 | Framework web |
| PyNFe | 0.6.5 | Geração, assinatura e transmissão de NF-e |
| BrazilFiscalReport | 0.6.6 | Geração de DANFE PDF |
| pyOpenSSL | 24.1.0 | Carregamento do certificado A1 |
| cryptography | 42.0.8 | Fernet (criptografia de tokens e senhas) |
| python-decouple | 3.8 | Variáveis de ambiente |
| SQLite | — | Banco de dados local |

---

## Licença

MIT — veja [LICENSE](LICENSE).

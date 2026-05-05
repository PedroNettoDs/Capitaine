# 🎯 MVP Simples Local — Capitaine Open-Source
**Objetivo:** Sistema single-user, local, que **emite NF-e pelo nome do produto**  
**Stack:** Python + Django + PyNFe + SQLite (zero dependências externas)  
**Timeline:** 1 semana (máximo)  
**Deploy:** Máquina local (seu sogro roda no computador dele)  
**Licença:** MIT ou LGPL-3.0 (open-source)  

---

## 📊 Simplificação Radical

### ❌ NÃO Vamos Fazer
- ❌ API REST (não precisa)
- ❌ React/Frontend complexo (vai ser CLI + HTML simples)
- ❌ Docker Compose (local = SQLite)
- ❌ Celery/Redis (tudo síncrono, local)
- ❌ Nginx/produção
- ❌ Autenticação/login
- ❌ Marketplace integrado (Shopee/ML futura)
- ❌ Múltiplos usuários

### ✅ VAMOS FAZER
- ✅ Django com **SQLite** (0 config)
- ✅ Admin Django para cadastro de produtos
- ✅ Uma **página HTML simples** para emitir NF-e
- ✅ PyNFe integrado — **geração + assinatura + envio SEFAZ**
- ✅ DANFE em PDF (download automático)
- ✅ Tudo open-source, roda offline, código limpo para estudar

---

## 📋 Estado Atual → Novo MVP

### Remover (Simplificar)
```
❌ apps/integrações (Shopee/ML)
❌ apps/estoque (controle avançado)
❌ apps/pedidos (desnecessário)
❌ Docker Compose
❌ Celery/Redis
❌ Frontend React complexo
❌ Nginx/Gunicorn
❌ PostgreSQL

Manter apenas:
✅ apps/produtos (simples)
✅ apps/fiscal (core)
✅ Django Admin
✅ 1 página HTML para emitir
```

---

## 🏗️ Nova Arquitetura (Ultra-minimalista)

```
capitaine-erp/
├── manage.py
├── requirements.txt           # Apenas: Django + PyNFe + BrazilFiscalReport
├── .env.local                 # Dados emitente
├── config/
│   ├── settings.py            # SIMPLIFICADO: SQLite, secret key única
│   └── urls.py
├── apps/
│   ├── produtos/
│   │   ├── models.py          # Só: Produto (nome, NCM, preço)
│   │   ├── admin.py           # Admin para cadastro
│   │   └── views.py
│   └── fiscal/
│       ├── models.py          # Certificado, ConfigFiscal, NotaFiscal (minimalista)
│       ├── services.py        # NFeService com PyNFe
│       ├── views.py           # Uma view: emitir_nfe (GET + POST)
│       ├── forms.py           # Form HTML simples
│       └── admin.py
├── templates/
│   ├── base.html              # Layout mínimo
│   ├── fiscal/
│   │   ├── emitir.html        # Formulário para emitir
│   │   └── sucesso.html       # Confirmação + link download DANFE
├── static/
│   └── style.css              # Mínimo de CSS
├── certs/
│   ├── .gitignore
│   └── certificado.p12        # Seu cert (não commitar)
└── README.md
```

---

## 🚀 Fase 1: Estrutura Base (1 dia)

### 1.1 Criar Projeto Django Limpo

```bash
# Criar diretório
mkdir capitaine-erp-local
cd capitaine-erp-local

# Venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  (Windows)

# Instalar apenas o necessário
pip install Django==5.1.4 pynfe==0.6.5 brazilfiscalreport==0.6.6 python-decouple==3.8

# Criar projeto Django
django-admin startproject config .
django-admin startapp produtos
django-admin startapp fiscal
```

### 1.2 `requirements.txt` (Mínimo)

```txt
Django==5.1.4
PyNFe==0.6.5
brazilfiscalreport==0.6.6
python-decouple==3.8
cryptography==43.0.0
pyopenssl==24.1.0
```

### 1.3 `config/settings.py` (Simplificado)

```python
import os
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-dev-key-change-in-production'
DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'produtos',
    'fiscal',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# SQLite (zero config!)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Variáveis de ambiente
FERNET_KEY = config('FERNET_KEY', default='dev-key-change')

# NF-e
NFE_CNPJ_EMITENTE = config('NFE_CNPJ_EMITENTE', default='12345678000190')
NFE_RAZAO_SOCIAL = config('NFE_RAZAO_SOCIAL', default='Sogro Comércio LTDA')
NFE_INSCRICAO_ESTADUAL = config('NFE_INSCRICAO_ESTADUAL', default='123456789012')
NFE_AMBIENTE = config('NFE_AMBIENTE', cast=int, default=2)  # 2=Homologação
NFE_CERTIFICADO_CAMINHO = config('NFE_CERTIFICADO_CAMINHO', default='./certs/certificado.p12')
NFE_CERTIFICADO_SENHA = config('NFE_CERTIFICADO_SENHA', default='sua_senha')
```

### 1.4 `.env.local`

```bash
# .env.local (NUNCA commitar!)
FERNET_KEY=sua-chave-fernet-dev

# Emitente (dados do sogro)
NFE_CNPJ_EMITENTE=12345678000190
NFE_RAZAO_SOCIAL=Sogro Comércio LTDA
NFE_NOME_FANTASIA=Loja Online
NFE_INSCRICAO_ESTADUAL=123456789012
NFE_ENDERECO_LOGRADOURO=Rua Exemplo
NFE_ENDERECO_NUMERO=100
NFE_ENDERECO_BAIRRO=Centro
NFE_ENDERECO_MUNICIPIO=3550308
NFE_ENDERECO_CEP=01310100
NFE_REGIME_TRIBUTARIO=3

# Certificado
NFE_CERTIFICADO_CAMINHO=./certs/certificado.p12
NFE_CERTIFICADO_SENHA=sua_senha_aqui

# SEFAZ
NFE_AMBIENTE=2
```

### 1.5 Testar Setup

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

# Acessar: http://localhost:8000/admin/
```

---

## 🎁 Fase 2: Models (1 dia)

### 2.1 `produtos/models.py` (Ultra-simples)

```python
from django.db import models

class Produto(models.Model):
    """Produto simples para emissão de NF-e"""
    nome = models.CharField(max_length=500)
    ncm = models.CharField(max_length=8, help_text="Ex: 12345678")
    cfop = models.CharField(max_length=4, default='5102', help_text="Código fiscal")
    csosn_icms = models.CharField(max_length=3, default='102', help_text="ICMS Simples")
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    descricao = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = 'Produtos'
    
    def __str__(self):
        return self.nome
```

### 2.2 `produtos/admin.py`

```python
from django.contrib import admin
from .models import Produto

@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ncm', 'preco')
    search_fields = ('nome', 'ncm')
```

### 2.3 `fiscal/models.py` (Minimalista)

```python
from django.db import models
from cryptography.fernet import Fernet
from django.conf import settings

class Certificado(models.Model):
    """Certificado digital A1"""
    cnpj = models.CharField(max_length=14, unique=True)
    caminho_arquivo = models.FileField(upload_to='certs/')
    _senha = models.BinaryField(null=True, blank=True, db_column='senha')
    ativo = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Cert {self.cnpj}"
    
    @property
    def senha(self):
        if not self._senha:
            return None
        cipher = Fernet(settings.FERNET_KEY.encode())
        return cipher.decrypt(self._senha).decode()
    
    @senha.setter
    def senha(self, valor):
        if valor:
            cipher = Fernet(settings.FERNET_KEY.encode())
            self._senha = cipher.encrypt(valor.encode())


class ConfigFiscal(models.Model):
    """Configuração fiscal centralizada"""
    REGIME_CHOICES = [(3, 'Simples Nacional')]
    AMBIENTE_CHOICES = [(1, 'Produção'), (2, 'Homologação')]
    
    cnpj = models.CharField(max_length=14, unique=True)
    razao_social = models.CharField(max_length=150)
    nome_fantasia = models.CharField(max_length=150, blank=True)
    inscricao_estadual = models.CharField(max_length=20)
    
    logradouro = models.CharField(max_length=150)
    numero = models.CharField(max_length=10)
    bairro = models.CharField(max_length=100)
    municipio_ibge = models.CharField(max_length=7)
    uf = models.CharField(max_length=2, default='SP')
    cep = models.CharField(max_length=8)
    
    regime_tributario = models.IntegerField(choices=REGIME_CHOICES, default=3)
    ambiente = models.IntegerField(choices=AMBIENTE_CHOICES, default=2)
    certificado = models.OneToOneField(Certificado, on_delete=models.PROTECT)
    
    proximo_numero_nfe = models.IntegerField(default=1)
    serie_nfe = models.IntegerField(default=1)
    
    def __str__(self):
        return f"{self.razao_social}"


class NotaFiscal(models.Model):
    """Nota Fiscal eletrônica (minimal)"""
    STATUS = [
        ('pendente', 'Pendente'),
        ('autorizada', 'Autorizada'),
        ('rejeitada', 'Rejeitada'),
    ]
    
    config = models.ForeignKey(ConfigFiscal, on_delete=models.CASCADE)
    numero = models.IntegerField()
    chave_acesso = models.CharField(max_length=44, unique=True)
    
    produto = models.ForeignKey('produtos.Produto', on_delete=models.PROTECT)
    quantidade = models.DecimalField(max_digits=10, decimal_places=4, default=1)
    
    xml_assinado = models.TextField(blank=True)
    danfe_pdf = models.FileField(upload_to='danfe/', null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS, default='pendente')
    protocolo = models.CharField(max_length=15, blank=True)
    mensagem = models.TextField(blank=True)
    
    data_criacao = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"NF-e {self.numero} - {self.produto.nome}"
```

### 2.4 `fiscal/admin.py`

```python
from django.contrib import admin
from .models import Certificado, ConfigFiscal, NotaFiscal

@admin.register(Certificado)
class CertificadoAdmin(admin.ModelAdmin):
    list_display = ('cnpj', 'ativo')

@admin.register(ConfigFiscal)
class ConfigFiscalAdmin(admin.ModelAdmin):
    list_display = ('razao_social', 'cnpj', 'ambiente')

@admin.register(NotaFiscal)
class NotaFiscalAdmin(admin.ModelAdmin):
    list_display = ('numero', 'produto', 'status', 'protocolo')
    readonly_fields = ('chave_acesso', 'data_criacao')
```

---

## 🔌 Fase 3: NFeService com PyNFe (2 dias)

### 3.1 `fiscal/services.py`

```python
"""
Serviço de emissão NF-e com PyNFe.
Geração → Assinatura → Transmissão SEFAZ → DANFE PDF
"""
import logging
import random
from decimal import Decimal
from datetime import datetime
from django.utils import timezone
from django.conf import settings

from pynfe.entidades import (
    Emitente, Endereco, Produto as PyNFeProduto, 
    ProdutoICMS, ProdutoPIS, ProdutoCOFINS, ProdutoIPI,
    NotaFiscal as PyNFeNotaFiscal, Destinatario
)
from pynfe.processamento import comunicacao, assinador
from pynfe.utils import obter_certificado, gerar_chave_acesso

logger = logging.getLogger(__name__)


class NFeService:
    """Serviço completo de emissão NF-e"""
    
    def __init__(self, config_fiscal):
        self.config = config_fiscal
        
        # Carregar certificado
        cert_path = config_fiscal.certificado.caminho_arquivo.path
        cert_senha = config_fiscal.certificado.senha
        
        try:
            self.certificado = obter_certificado(cert_path, cert_senha)
            logger.info("✓ Certificado carregado")
        except Exception as e:
            logger.error(f"✗ Erro ao carregar certificado: {e}")
            raise ValueError(f"Certificado inválido: {e}")
    
    def gerar_chave_acesso(self, numero, serie):
        """Gera chave de acesso (44 dígitos) para NF-e"""
        cnf = random.randint(10000000, 99999999)
        
        chave = gerar_chave_acesso(
            uf=35,  # SP
            aamm=datetime.now().strftime('%Y%m'),
            cnpj=self.config.cnpj.replace('.', '').replace('/', ''),
            modelo=55,
            serie=serie,
            numero=numero,
            tipo_emissao=1,  # Normal
            cnf=cnf
        )
        
        return chave
    
    def montar_xml(self, nota, produto, quantidade):
        """Monta XML da NF-e usando PyNFe"""
        
        # Emitente
        emitente = Emitente(
            razao_social=self.config.razao_social,
            nome_fantasia=self.config.nome_fantasia,
            cnpj=self.config.cnpj.replace('.', '').replace('/', ''),
            inscricao_estadual=self.config.inscricao_estadual,
            inscricao_estadual_uf='SP',
            endereco_logradouro=self.config.logradouro,
            endereco_numero=self.config.numero,
            endereco_bairro=self.config.bairro,
            endereco_municipio=int(self.config.municipio_ibge),
            endereco_uf=self.config.uf,
            endereco_cep=self.config.cep.replace('-', ''),
        )
        
        # Destinatário (ambiente de teste)
        destinatario = Destinatario(
            razao_social="NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL",
            cnpj="16716114000172",
            endereco_logradouro="Rua Teste",
            endereco_numero="1",
            endereco_bairro="Bairro",
            endereco_municipio=3550308,
            endereco_uf="SP",
            endereco_cep="01310100",
            indicador_inscricao_estadual=2,
        )
        
        # Produto
        pynfe_produto = PyNFeProduto(
            codigo=produto.id,
            descricao=produto.nome,
            ncm=produto.ncm,
            cfop=produto.cfop,
            unidade='UN',
            quantidade=quantidade,
            valor_unitario=produto.preco,
            produto_icms=ProdutoICMS(origem=0, csosn=int(produto.csosn_icms)),
            produto_pis=ProdutoPIS(cst=49),
            produto_cofins=ProdutoCOFINS(cst=49),
            produto_ipi=ProdutoIPI(cst=99),
        )
        
        # NF-e
        nfe = PyNFeNotaFiscal(
            emitente=emitente,
            destinatario=destinatario,
            produtos=[pynfe_produto],
            data_emissao=timezone.now(),
            data_saida_entrada=timezone.now(),
            natureza_operacao="VENDA",
            tipo_documento=55,
            serie=nota.config.serie_nfe,
            numero_nf=nota.numero,
            chave_acesso=nota.chave_acesso,
            tipo_emissao=1,
            ambiente=self.config.ambiente,
            indicador_presenca=0,
            informacoes_complementares_interesse_contribuinte=(
                "DOCUMENTO EMITIDO POR MEI OU EPP OPTANTE PELO SIMPLES NACIONAL\n"
                "NAO GERA DIREITO A CREDITO FISCAL DE IPI"
            ),
        )
        
        return str(nfe)
    
    def assinar_xml(self, xml):
        """Assina XML com certificado A1"""
        try:
            xml_assinado = assinador.assinar_xml(xml, self.certificado)
            logger.info("✓ XML assinado")
            return xml_assinado
        except Exception as e:
            logger.error(f"✗ Erro ao assinar: {e}")
            raise
    
    def transmitir(self, xml_assinado):
        """Transmite para SEFAZ e retorna resposta"""
        try:
            resposta = comunicacao.enviar_lote(
                xml=xml_assinado,
                certificado=self.certificado,
                ambiente=self.config.ambiente,
                uf='SP',
            )
            logger.info(f"✓ Transmissão OK: {resposta}")
            return resposta
        except Exception as e:
            logger.error(f"✗ Erro na transmissão: {e}")
            return {'status': 'erro', 'mensagem': str(e)}
    
    def emitir(self, nota, produto, quantidade):
        """Fluxo completo: XML → Assina → Transmite → DANFE"""
        try:
            # 1. Gerar XML
            logger.info(f"1. Gerando XML...")
            xml = self.montar_xml(nota, produto, quantidade)
            
            # 2. Assinar
            logger.info(f"2. Assinando...")
            xml_assinado = self.assinar_xml(xml)
            nota.xml_assinado = xml_assinado
            nota.save()
            
            # 3. Transmitir
            logger.info(f"3. Transmitindo...")
            resposta = self.transmitir(xml_assinado)
            
            # 4. Processar resposta
            if resposta.get('status') == 'autorizada':
                nota.status = 'autorizada'
                nota.protocolo = resposta.get('protocolo', '')
                logger.info(f"✅ NF-e {nota.chave_acesso} AUTORIZADA!")
                return True
            else:
                nota.status = 'rejeitada'
                nota.mensagem = resposta.get('mensagem', 'Erro desconhecido')
                logger.warning(f"❌ NF-e rejeitada: {nota.mensagem}")
                return False
        
        except Exception as e:
            nota.status = 'rejeitada'
            nota.mensagem = str(e)
            logger.error(f"💥 Erro: {e}")
            return False
        
        finally:
            nota.save()
```

---

## 🎨 Fase 4: Interface HTML Simples (1 dia)

### 4.1 `templates/base.html`

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Capitaine NF-e{% endblock %}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 500px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            padding: 30px;
        }
        h1 {
            color: #333;
            margin-bottom: 30px;
            text-align: center;
            font-size: 24px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            color: #555;
            font-weight: 500;
        }
        input, select {
            width: 100%;
            padding: 10px;
            border: 2px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
        }
        input:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            width: 100%;
            padding: 12px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 4px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: background 0.3s;
        }
        button:hover {
            background: #764ba2;
        }
        .alert {
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 20px;
        }
        .alert-success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .alert-error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .link {
            text-align: center;
            margin-top: 20px;
        }
        .link a {
            color: #667eea;
            text-decoration: none;
        }
        .link a:hover {
            text-decoration: underline;
        }
    </style>
    {% block extra_css %}{% endblock %}
</head>
<body>
    <div class="container">
        {% block content %}{% endblock %}
    </div>
</body>
</html>
```

### 4.2 `templates/fiscal/emitir.html`

```html
{% extends 'base.html' %}

{% block title %}Emitir NF-e{% endblock %}

{% block content %}
<h1>📄 Emitir Nota Fiscal</h1>

{% if messages %}
    {% for message in messages %}
        <div class="alert alert-{% if message.tags %}{{ message.tags }}{% endif %}">
            {{ message }}
        </div>
    {% endfor %}
{% endif %}

<form method="post">
    {% csrf_token %}
    
    <div class="form-group">
        <label for="id_produto">Selecione um Produto:</label>
        <select name="produto" id="id_produto" required>
            <option value="">-- Escolha um produto --</option>
            {% for produto in produtos %}
                <option value="{{ produto.id }}">
                    {{ produto.nome }} (R$ {{ produto.preco }})
                </option>
            {% endfor %}
        </select>
    </div>
    
    <div class="form-group">
        <label for="id_quantidade">Quantidade:</label>
        <input type="number" name="quantidade" id="id_quantidade" 
               value="1" step="0.01" required>
    </div>
    
    <button type="submit">🚀 Emitir NF-e</button>
</form>

<div class="link">
    <a href="{% url 'admin:index' %}">📊 Admin (cadastrar produtos)</a>
</div>
{% endblock %}
```

### 4.3 `templates/fiscal/sucesso.html`

```html
{% extends 'base.html' %}

{% block title %}NF-e Emitida{% endblock %}

{% block content %}
<h1>✅ NF-e Emitida com Sucesso!</h1>

<div class="alert alert-success">
    <strong>Chave de Acesso:</strong><br>
    {{ nota.chave_acesso }}
</div>

<div style="background: #f5f5f5; padding: 15px; border-radius: 4px; margin-bottom: 20px;">
    <p><strong>Número:</strong> {{ nota.numero }}</p>
    <p><strong>Produto:</strong> {{ nota.produto.nome }}</p>
    <p><strong>Quantidade:</strong> {{ nota.quantidade }}</p>
    <p><strong>Protocolo:</strong> {{ nota.protocolo }}</p>
    <p><strong>Status:</strong> {{ nota.get_status_display }}</p>
</div>

{% if nota.danfe_pdf %}
    <a href="{{ nota.danfe_pdf.url }}" download style="display: block; text-align: center; padding: 12px; background: #28a745; color: white; border-radius: 4px; text-decoration: none; font-weight: bold; margin-bottom: 20px;">
        📥 Baixar DANFE (PDF)
    </a>
{% endif %}

<div class="link">
    <a href="{% url 'fiscal:emitir' %}">➕ Emitir outra NF-e</a> |
    <a href="{% url 'admin:fiscal_notafiscal_changelist' %}">📋 Ver todas</a>
</div>
{% endblock %}
```

### 4.4 `fiscal/views.py`

```python
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from produtos.models import Produto
from .models import NotaFiscal, ConfigFiscal
from .services import NFeService

@require_http_methods(["GET", "POST"])
def emitir_nfe(request):
    """View para emitir NF-e pelo nome do produto"""
    
    if request.method == 'POST':
        produto_id = request.POST.get('produto')
        quantidade = request.POST.get('quantidade', 1)
        
        try:
            produto = Produto.objects.get(id=produto_id)
            config = ConfigFiscal.objects.first()
            
            if not config:
                messages.error(request, "Configuração fiscal não encontrada no admin!")
                return redirect('fiscal:emitir')
            
            # Gerar número e chave
            numero = config.proximo_numero_nfe
            config.proximo_numero_nfe += 1
            config.save()
            
            service = NFeService(config)
            chave = service.gerar_chave_acesso(numero, config.serie_nfe)
            
            # Criar registro
            nota = NotaFiscal.objects.create(
                config=config,
                numero=numero,
                chave_acesso=chave,
                produto=produto,
                quantidade=quantidade,
            )
            
            # Emitir
            sucesso = service.emitir(nota, produto, quantidade)
            
            if sucesso:
                messages.success(request, f"NF-e {numero} emitida com sucesso!")
                return render(request, 'fiscal/sucesso.html', {'nota': nota})
            else:
                messages.error(request, f"Erro: {nota.mensagem}")
        
        except Produto.DoesNotExist:
            messages.error(request, "Produto não encontrado!")
        except Exception as e:
            messages.error(request, f"Erro inesperado: {e}")
        
        return redirect('fiscal:emitir')
    
    # GET
    produtos = Produto.objects.all()
    return render(request, 'fiscal/emitir.html', {'produtos': produtos})
```

### 4.5 `fiscal/urls.py`

```python
from django.urls import path
from . import views

app_name = 'fiscal'

urlpatterns = [
    path('emitir/', views.emitir_nfe, name='emitir'),
]
```

### 4.6 `config/urls.py`

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('fiscal/', include('fiscal.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 📦 Fase 5: BrazilFiscalReport para DANFE (1 dia)

### 5.1 Atualizar `fiscal/views.py` para gerar DANFE

```python
# Adicionar ao imports
from brazilfiscalreport.danfe import DANFE
from django.core.files.base import ContentFile
from lxml import etree

# Após sucesso de emissão na view ou em um comando manage.py

def gerar_danfe(nota):
    """Gera DANFE em PDF a partir do XML"""
    try:
        if not nota.xml_assinado:
            return False
        
        # Parsear XML
        root = etree.fromstring(nota.xml_assinado.encode())
        
        # Gerar DANFE
        danfe = DANFE.from_etree(root)
        pdf_bytes = danfe.render()
        
        # Salvar
        arquivo = ContentFile(pdf_bytes, name=f"danfe_{nota.chave_acesso}.pdf")
        nota.danfe_pdf = arquivo
        nota.save()
        
        logger.info(f"✓ DANFE gerada para {nota.chave_acesso}")
        return True
    except Exception as e:
        logger.error(f"Erro ao gerar DANFE: {e}")
        return False
```

---

## 🎯 Fase 6: Teste em Homologação SEFAZ (1 dia)

### Checklist de Testes

```
[ ] Certificado A1 obtido e colocado em ./certs/
[ ] Dados do emitente (CNPJ, IE, Endereço) preenchidos no admin
[ ] Produtos cadastrados no admin
[ ] Acessar http://localhost:8000/fiscal/emitir/
[ ] Selecionar produto e quantidade
[ ] Clicar "Emitir NF-e"
[ ] Verificar XML assinado (admin → NotaFiscal)
[ ] Verificar protocolo SEFAZ (admin → NotaFiscal.protocolo)
[ ] Baixar DANFE em PDF
[ ] Validar chave de acesso (44 dígitos)
```

---

## 📄 Estrutura Final

```
capitaine-erp-local/
├── manage.py
├── db.sqlite3              ← Banco de dados local
├── requirements.txt
├── .env.local
├── .gitignore
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── asgi.py
├── produtos/
│   ├── migrations/
│   ├── __init__.py
│   ├── models.py
│   ├── admin.py
│   └── apps.py
├── fiscal/
│   ├── migrations/
│   ├── __init__.py
│   ├── models.py
│   ├── services.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── apps.py
├── templates/
│   ├── base.html
│   └── fiscal/
│       ├── emitir.html
│       └── sucesso.html
├── static/
│   └── style.css           (opcional)
├── media/
│   ├── danfe/              ← PDFs salvos aqui
│   └── certs/              ← Certificados
├── certs/
│   ├── .gitignore
│   └── certificado.p12     ← COLOCAR AQUI
├── README.md
└── LICENSE                 ← MIT ou LGPL
```

---

## 🚀 Começar Agora (5 minutos)

```bash
# 1. Clone ou crie novo
mkdir capitaine-erp-local && cd capitaine-erp-local

# 2. Criar ambiente
python -m venv venv
source venv/bin/activate

# 3. Instalar
pip install -r requirements.txt

# 4. Migrations
python manage.py migrate

# 5. Admin user
python manage.py createsuperuser

# 6. Rodar
python manage.py runserver

# 7. Acessar
# http://localhost:8000/admin/       ← Cadastrar certificado e config
# http://localhost:8000/fiscal/emitir/ ← Emitir NF-e
```

---

## 💡 Filosofia deste MVP

✅ **Simples** — apenas o essencial  
✅ **Open-source** — MIT/LGPL, estude o código  
✅ **Local** — roda em um computador, zero cloud  
✅ **Aprendizado** — comentado, fácil entender PyNFe  
✅ **Extensível** — base sólida para futuros recursos  

---

## 🎓 Próximos Passos (Futuros, fora do escopo MVP)

- [ ] Adicionar CLI (`manage.py emitir_nfe --produto="Nome" --qtd=1`)
- [ ] Integração Shopee/ML (webhook simples)
- [ ] Cancelamento de NF-e
- [ ] Suporte a NFC-e (modelo 65)
- [ ] Webinterface melhorada (HTML + CSS real)
- [ ] Testes automatizados

---

## 📝 README.md para seu sogro

```markdown
# Capitaine NF-e — Emissor Local

Sistema open-source para emissão de Notas Fiscais Eletrônicas (NF-e).

## Instalação

1. Clonar repositório
2. `pip install -r requirements.txt`
3. `python manage.py migrate`
4. `python manage.py createsuperuser`
5. Colocar certificado em `./certs/certificado.p12`
6. Acessar admin: `http://localhost:8000/admin/`
   - Cadastrar Certificado Digital
   - Preencher Config Fiscal
   - Cadastrar Produtos
7. Acessar: `http://localhost:8000/fiscal/emitir/`

## Uso

1. Escolher produto
2. Digitar quantidade
3. Clicar "Emitir NF-e"
4. Baixar DANFE em PDF

## Suporte

Código aberto. Veja `fiscal/services.py` para entender o fluxo.
```

---

**Quer começar já? Siga os 5 minutos acima. Depois vou detalhando cada fase conforme você avança.** 🚀
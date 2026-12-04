<div align="center">

<img src="assets/gnotes.svg" width="104" alt="GNOTES"/>

# `GNOTES`

**GABRIEL NOTES** · bloco de notas local com estética de terminal e cofre opcional.

`LOCAL-FIRST` · `OFFLINE` · `PYQT6` · `AES-256 + HMAC-SHA256`

<br/>

<img alt="Python" src="https://img.shields.io/badge/PYTHON-3.10%2B-00ff9c?style=for-the-badge&labelColor=050805&logo=python&logoColor=00ff9c"/>
<img alt="PyQt6" src="https://img.shields.io/badge/PYQT-6-00ff9c?style=for-the-badge&labelColor=050805&logo=qt&logoColor=00ff9c"/>
<img alt="OpenSSL" src="https://img.shields.io/badge/OPENSSL-AES--256-00ff9c?style=for-the-badge&labelColor=050805&logo=openssl&logoColor=00ff9c"/>
<img alt="Local" src="https://img.shields.io/badge/STATUS-LOCAL--ONLY-00ff9c?style=for-the-badge&labelColor=050805"/>

</div>

```text
   ██████╗ ███╗   ██╗ ██████╗ ████████╗███████╗███████╗
  ██╔════╝ ████╗  ██║██╔═══██╗╚══██╔══╝██╔════╝██╔════╝
  ██║  ███╗██╔██╗ ██║██║   ██║   ██║   █████╗  ███████╗
  ██║   ██║██║╚██╗██║██║   ██║   ██║   ██╔══╝  ╚════██║
  ╚██████╔╝██║ ╚████║╚██████╔╝   ██║   ███████╗███████║
   ╚═════╝ ╚═╝  ╚═══╝ ╚═════╝    ╚═╝   ╚══════╝╚══════╝

        > escreva. salve. tranque. desapareça._
```

## `>_` VISÃO GERAL

GNOTES é um bloco de notas desktop feito para uso pessoal, offline e local. A interface segue a estética hacker/matrix: fundo escuro, verde neon, fonte monoespaçada e números de linha.

O texto pode ser salvo normalmente ou protegido com uma passphrase. Tudo fica na sua máquina. Não existe conta, nuvem, telemetria ou sincronização.

> **GNOTES = Gabriel Notes.**

## `>_` RECURSOS

| Recurso | Estado |
|---|---|
| Editor com números de linha e destaque da linha atual | `ATIVO` |
| Novo, abrir, salvar e salvar como | `ATIVO` |
| Escolha de pasta padrão para notas | `ATIVO` |
| Buscar, próxima ocorrência e anterior | `ATIVO` |
| Contagem de linhas, coluna, palavras, caracteres e blocos | `ATIVO` |
| Criptografia opcional de toda a nota | `ATIVO` |
| Descriptografia com passphrase | `ATIVO` |
| Modo furtivo visual | `ATIVO` |
| Interface PyQt6 estilizada | `ATIVO` |
| Launcher desktop e menu de aplicativos | `ATIVO` |

## `>_` INSTALAÇÃO

### Dependências

- Python 3.10+
- PyQt6 6.5+
- OpenSSL no `PATH`

Em Arch Linux:

```bash
sudo pacman -S python-pyqt6 openssl
```

Ou via `pip`:

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### Clonar e executar

```bash
git clone https://github.com/devgah/gnotes.git
cd gnotes
./bin/gnotes
```

### Instalar o launcher local

```bash
mkdir -p ~/.local/bin ~/.local/share/applications
ln -sf "$PWD/bin/gnotes" ~/.local/bin/gnotes
install -Dm644 packaging/gnotes.desktop ~/.local/share/applications/gnotes.desktop
install -Dm644 assets/gnotes.svg ~/.local/share/icons/hicolor/scalable/apps/gnotes.svg
update-desktop-database ~/.local/share/applications
```

Depois use `SUPER+D` e procure por **GNOTES**.

## `>_` ATALHOS

| Atalho | Ação |
|---|---|
| `Ctrl+N` | Nova nota |
| `Ctrl+O` | Abrir nota |
| `Ctrl+S` | Salvar |
| `Ctrl+Shift+S` | Salvar como |
| `Ctrl+F` | Buscar |
| `F3` / `Shift+F3` | Próxima / anterior |
| `Ctrl+L` | Limpar nota |
| `Ctrl+E` | Alternar cofre da nota |
| `Ctrl+Q` | Sair |
| `Esc` | Fechar busca |

## `>_` MODO FURTIVO

Acesse:

```text
CONFIG  ->  MODO FURTIVO
```

Quando ativado, a interface esconde as evidências visuais de criptografia:

- botão de criptografar/descriptografar;
- estado `[ PLAINTEXT ]` / `[ ENCRYPTED ]`;
- rótulo do algoritmo no rodapé;
- modo no título da janela;
- subtítulo com a palavra `ENCRYPTED`;
- mensagens e diálogos com termos de criptografia.

O modo furtivo é **apenas visual**. O envelope criptografado continua existindo no arquivo, e a passphrase continua sendo solicitada quando o cofre é usado. Ele não esconde o conteúdo do sistema de arquivos nem oferece negação plausível.

## `>_` CRIPTOGRAFIA

O cofre usa o binário `openssl` para a cifra e a biblioteca padrão do Python para derivação de chave e autenticação.

```text
passphrase
    │
    ▼
PBKDF2-HMAC-SHA256 · 300.000 iterações · salt aleatório de 16 bytes
    │
    ├── chave AES-256
    └── chave HMAC-SHA256
             │
plaintext ──► AES-256-CBC ──► ciphertext ──► HMAC-SHA256
                              │
                              ▼
                 salt || iv || tag || ciphertext
                              │
                              ▼
                 base64 + envelope GNOTES-ENC-V2
```

- `AES-256-CBC` com IV aleatório de 16 bytes.
- `HMAC-SHA256` em modo encrypt-then-MAC para detectar senha errada ou conteúdo alterado.
- Verificação em tempo constante antes de descriptografar.
- A passphrase fica somente na memória do processo.
- Não há recuperação de senha: perdeu a passphrase, perdeu o acesso.
- O formato do envelope é identificável em disco.

> **Aviso:** este é um projeto pessoal, não uma auditoria criptográfica. Para ameaças sérias, prefira ferramentas maduras como `age` ou `GPG`.

## `>_` ESTRUTURA

```text
gnotes/
├── assets/
│   └── gnotes.svg
├── bin/
│   └── gnotes
├── gnotes/
│   ├── app.py
│   ├── crypto.py
│   ├── editor.py
│   ├── theme.py
│   └── __main__.py
├── packaging/
│   └── gnotes.desktop
├── tests/
│   └── test_crypto.py
├── requirements.txt
└── README.md
```

## `>_` TESTES

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Os testes cobrem roundtrip, texto vazio, Unicode, passphrase incorreta, adulteração do envelope e passphrase vazia.

## `>_` FILOSOFIA

```text
sem conta
sem nuvem
sem telemetria
sem rastreamento
sem desculpa
```

Seus textos pertencem a você. O resto é ruído.

---

<div align="center">

**GNOTES** · feito por [Gabriel Rossi](https://github.com/devgah)

`// FIM DA TRANSMISSÃO`

</div>

# Bot.controle - Discord Expense Tracker

Um bot do Discord que registra despesas automaticamente na sua planilha Google Sheets através de comandos slash.

## 🚀 Funcionalidades

- **Comandos Slash**: Interface moderna do Discord para registro de despesas
- **Validação de Dados**: Validação completa dos dados antes do envio
- **Integração Google Sheets**: Conexão direta com planilha via Google Apps Script
- **Busca Inteligente**: Encontra automaticamente a linha correta baseada no mês
- **Tratamento de Erros**: Feedback claro em português para todos os erros
- **Status de Conexão**: Verificação do status da integração com Google Sheets

## 📋 Comandos Disponíveis

### `/registrar`
Registra uma nova despesa na planilha.

**Parâmetros:**
- `descricao`: Descrição da despesa (ex: "anel")
- `valor`: Valor total em reais (ex: "200,00")
- `parcelado`: Se é parcelado ("sim" ou "não")
- `parcelas`: Número de parcelas (0 se não parcelado)
- `mes_compra`: Mês da compra no formato YYYY-MM (ex: "2025-09")

**Exemplo:**

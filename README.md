# Smart Research - Interview Tracking Dashboard (Streamlit)

## Estrutura
- app.py -> dashboard
- dataset.py -> leitura (Excel ou Google Sheets)
- config.py -> cores, colunas e defaults
- functions/ -> KPIs, gráficos e PDF

## Rodar local (Excel)
pip install -r requirements.txt
streamlit run app.py

## Google Sheets (seguro por padrão)
### secrets.toml (exemplo)
sheet_id = "SEU_SHEET_ID"
worksheet_name = "Interview Report"

[security]
show_pii_password = "uma-senha-forte"

[gcp_service_account]
type = "service_account"
project_id = "..."
private_key_id = "..."
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
client_email = "....iam.gserviceaccount.com"
client_id = "..."
token_uri = "https://oauth2.googleapis.com/token"

## PII (dados sensíveis)
Por padrão, o dashboard esconde:
- Participant
- Interview link
- Transcript File

Para liberar PII na sessão:
- Configure `security.show_pii_password` e digite a senha no sidebar.

## PDF
Inclui KPIs, meta e gráficos principais.
Para exportar gráficos como imagem, precisa do kaleido.

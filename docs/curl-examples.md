# Приклади запитів curl

```bash
curl http://127.0.0.1:8000/items
curl "http://127.0.0.1:8000/items?status=new&sort=-created_at"
curl -X PATCH http://127.0.0.1:8000/items/1 -H "Content-Type: application/json" -d '{"status":"in_progress"}'
curl -X DELETE http://127.0.0.1:8000/items/1
```

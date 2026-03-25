🎮 GAME AI ASSISTANT

Bot AI tra cứu dữ liệu game dùng RAG + Elasticsearch + Embedding
Kèm ELK để theo dõi log Telegram.

🚀 Chạy project
▶️ Lần đầu
run\run_first_bot.bat
🔄 Update data
run\run_update_bot.bat
▶️ Chạy bot thủ công
python main.py
🔄 Luồng hoạt động
Telegram
→ Bot nhận câu hỏi
→ Query Elasticsearch (alias)
→ Generate answer
→ Trả lời user

→ Đồng thời:
→ Ghi log vào logs/telegram_updates.jsonl
→ Logstash đọc file
→ Đẩy vào Elasticsearch (telegram_logs)
→ Kibana hiển thị
🌐 URL kiểm tra
📊 Kibana (xem log)
http://localhost:5601

→ Discover → chọn: telegram_logs

🧠 Elasticsearch
http://localhost:9200
📁 File quan trọng
logs/bot.log                  → log kỹ thuật
logs/telegram_updates.jsonl   → log Telegram (ELK đọc file này)
⚠️ Lưu ý
Bot đọc data qua:
game_knowledge_alias
## Cách hoạt động của versioned index và alias

Project không index dữ liệu trực tiếp vào index bot đang dùng.

Thay vào đó, mỗi lần build sẽ:

1. Tạo một index mới, ví dụ:
   `game_knowledge_20260325_101500`

2. Index toàn bộ dữ liệu mới vào index này

3. Đổi alias:
   `game_knowledge_alias`

   từ index cũ sang index mới

Ví dụ:

- Trước khi update:
  `game_knowledge_alias → game_knowledge_20260323_151915`

- Sau khi update:
  `game_knowledge_alias → game_knowledge_20260325_101500`

Bot luôn query qua alias `game_knowledge_alias`, nên sau khi switch alias, bot sẽ tự dùng data mới mà không cần sửa code.
--------------------------------------
Không thấy log mới:
👉 kiểm tra file telegram_updates.jsonl trước
✅ Flow chạy nhanh mỗi ngày
docker compose up -d
→ python main.py
→ hỏi bot Telegram
→ mở Kibana xem log
🧪 Test
python -m test.test_search
python -m test.test_rag

🔥 DONE – chạy bot, hỏi, xem log, hết.
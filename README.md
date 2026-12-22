# IE212-Sale-Reservation-API

## Cài đặt (Windows, PowerShell)

Cần Python 3.14. Chạy trong thư mục gốc của repo:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Mở http://127.0.0.1:8000/.

Nếu PowerShell chặn `Activate.ps1`, bỏ qua bước đó và thay `python` bằng `.\.venv\Scripts\python.exe` trong các lệnh sau.

## Quy ước

- Không commit `.venv/` hay `venv/`: môi trường ảo chứa đường dẫn riêng của từng máy.
- Thêm thư viện mới thì ghi tên và phiên bản vào `requirements.txt` rồi commit file đó.
- Sau khi pull, chạy lại `python -m pip install -r requirements.txt` nếu file này thay đổi.

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import xmlrpc.client
import uvicorn
import os

app = FastAPI()

# Template ve Static ayarları
# (Basitlik için HTML'i 'templates' klasöründen değil direkt string olarak da dönebilirdik ama
# profesyonel yapı için templates kullanıyoruz. Kullanıcı klasörü oluşturmalı.)
templates = Jinja2Templates(directory="templates")

# Mock Controller (Gerçek GNU Radio yoksa hata vermesin diye)
class MockRadioController:
    def __init__(self):
        self.is_alarm_active = False
        self.current_pty = 10
        self.current_text = "Normal Yayin"
        print("[MOCK] Radyo Kontrolcüsü Başlatıldı (Simülasyon Modu)")

    def activate_alarm(self, text):
        self.is_alarm_active = True
        self.current_pty = 31
        self.current_text = text
        print(f"[MOCK] ALARM AKTİF! PTY: 31, Mesaj: {text}")
        return True

    def deactivate_alarm(self):
        self.is_alarm_active = False
        self.current_pty = 10
        self.current_text = "Normal Yayin"
        print("[MOCK] Alarm Deaktif. PTY: 10")
        return True

# Gerçek bağlantıyı dene, olmazsa Mock kullan
try:
    # Gerçek sistemde burası GNU Radio'nun XMLRPC portu olacak
    real_server = xmlrpc.client.ServerProxy("http://localhost:8080")
    # Basit bir check yapalım (Bu metodun GR'da tanımlı olması gerekir, şimdilik pass)
    # real_server.system.listMethods() 
    controller = MockRadioController() # Güvenli mod için şimdilik Mock kullanıyoruz
except:
    controller = MockRadioController()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "is_alarm": controller.is_alarm_active,
        "current_text": controller.current_text
    })

@app.post("/toggle_alarm")
async def toggle_alarm(request: Request, rds_text: str = Form(...), action: str = Form(...)):
    if action == "activate":
        controller.activate_alarm(rds_text)
    else:
        controller.deactivate_alarm()
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "is_alarm": controller.is_alarm_active,
        "current_text": controller.current_text
    })

if __name__ == "__main__":
    # Klasörleri oluştur (Eğer yoksa)
    if not os.path.exists("templates"):
        os.makedirs("templates")
    
    # Sunucuyu başlat
    uvicorn.run(app, host="127.0.0.1", port=8000)

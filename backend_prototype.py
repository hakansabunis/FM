import xmlrpc.client
import time

# Bu script, GNU Radio'da çalışan XMLRPC sunucusuna bağlanarak
# PTY (Program Type) ve Radiotext değerlerini değiştirmeyi simüle eder.

# GNU Radio'daki "XMLRPC Server" bloğunun adresi (Varsayılan: localhost:8080)
# Gerçek sistemde bu IP adresi Linux makinenin IP'si olacak.
GR_SERVER_URL = "http://localhost:8080"

class RadioController:
    def __init__(self, url):
        self.server = xmlrpc.client.ServerProxy(url)
        self.is_alarm_active = False

    def check_connection(self):
        try:
            # Basit bir metod çağırarak bağlantıyı test et (örn: get_pty)
            # Not: Gerçek GRC akışında 'get_pty' adında bir değişken olmalı.
            current_pty = self.server.get_pty() 
            print(f"[BAĞLANDI] Sunucu erişilebilir. Mevcut PTY: {current_pty}")
            return True
        except Exception as e:
            print(f"[HATA] Sunucuya bağlanılamadı: {e}")
            print("İpucu: GNU Radio akışının çalıştığından ve XMLRPC Server bloğunun aktif olduğundan emin olun.")
            return False

    def activate_alarm(self):
        """Alarm modunu (PTY 31) aktif eder."""
        print("\n!!! ALARM MODU BAŞLATILIYOR !!!")
        try:
            # 1. PTY kodunu 31 (Alarm) yap
            self.server.set_pty(31) 
            
            # 2. RDS Metnini güncelle
            self.server.set_radiotext("ACIL DURUM - ALARM AKTIF - LUTFEN DIKKAT")
            
            # 3. (Opsiyonel) Ses kaynağını değiştir (Selector bloğu varsa)
            # self.server.set_audio_source(1) # 1: Alarm Sesi
            
            self.is_alarm_active = True
            print("[BAŞARILI] Sinyal PTY 31 olarak ayarlandı.")
        except Exception as e:
            print(f"[HATA] Alarm açılamadı: {e}")

    def deactivate_alarm(self):
        """Normal yayına döner."""
        print("\n--- Normal Yayına Dönülüyor ---")
        try:
            # 1. PTY kodunu normale (örn. 10 - Pop Music) döndür
            self.server.set_pty(10)
            
            # 2. RDS Metnini normale döndür
            self.server.set_radiotext("Normal Yayin Akisi - FM 100.0")
            
            self.is_alarm_active = False
            print("[BAŞARILI] Sinyal normale döndü.")
        except Exception as e:
            print(f"[HATA] Normal moda geçilemedi: {e}")

if __name__ == "__main__":
    # Test Simülasyonu
    controller = RadioController(GR_SERVER_URL)
    
    print("Sistem Hazır. Komut bekleniyor...")
    print("1: Alarmı Başlat")
    print("2: Alarmı Durdur")
    print("3: Bağlantı Testi")
    print("q: Çıkış")

    while True:
        cmd = input("\nKomut > ")
        if cmd == '1':
            controller.activate_alarm()
        elif cmd == '2':
            controller.deactivate_alarm()
        elif cmd == '3':
            controller.check_connection()
        elif cmd == 'q':
            break

"""Akademik diyagramlar (Graphviz) ve Gantt şeması.  Çalıştırma: python -m scripts.diagrams"""
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from kredi_risk import config as C

D = C.REPORT_DIR / "diagrams"
HEAD = ('digraph G{graph[dpi=160,pad=0.3,nodesep=0.35,ranksep=0.4,fontname="DejaVu Sans"];'
        'node[shape=box,style="rounded,filled",fillcolor="#EFF6FF",color="#2563EB",fontname="DejaVu Sans",fontsize=11,fontcolor="#0F172A"];'
        'edge[color="#475569",fontname="DejaVu Sans",fontsize=9];')
Q = 'shape=diamond,style=filled,fillcolor="#FEF3C7",color="#F59E0B"'
G = {
 "1_is_akisi": f'''rankdir=TB; a[label="Banka çalışanı profili ve kredi koşullarını girer"]; b[label="Bilgiler geçerli mi?",{Q}]; c[label="Alan bazında hata mesajı"];
   d[label="Kredi/gelir oranını hesapla"]; e[label="XGBoost temerrüt olasılığını (PD) tahmin eder"]; f[label="PD %33 eşiğinin altında mı?",{Q}];
   g[label="UYGUN",fillcolor="#D1FAE5",color="#059669"]; h[label="RİSKLİ",fillcolor="#FEE2E2",color="#DC2626"]; p[label="Taksit, toplam geri ödeme, toplam faiz"]; i[label="Senaryoları karşılaştır (-%20, -%40, özel)"];
   l[label="Nihai karar: banka çalışanı",fillcolor="#D1FAE5",color="#059669"]; a->b; b->c[label="Hayır"]; c->a; b->d[label="Evet"]; d->e->f; f->g[label="Evet"]; f->h[label="Hayır"]; g->p; h->p; p->i->l; i->a[label="Yeni koşul",style=dashed];''',
 "2_use_case": '''rankdir=LR; U[label="Banka çalışanı",shape=box,fillcolor="#E2E8F0"]; S[label="Karar destek sistemi",fillcolor="#E2E8F0"]; M[label="ML modeli",fillcolor="#E2E8F0"];
   node[shape=ellipse]; u1[label="Başvuru girme"]; u2[label="Risk ve ödeme özetini görme"]; u3[label="Senaryo ekleme"]; u4[label="Senaryoları karşılaştırma"];
   v[label="Girdi doğrulama"]; o[label="Ödeme planı hesaplama"]; t[label="Temerrüt olasılığı tahmini"];
   U->{u1 u2 u3 u4}[arrowhead=none]; u1->v[style=dashed,label="include"]; {u2 u3}->t[style=dashed,label="include"]; {u2 u3}->o[style=dashed,label="include"]; v->S[arrowhead=none]; o->S[arrowhead=none]; t->M[arrowhead=none];''',
 "3_mimari": '''rankdir=TB; subgraph cluster_ui{label="Tarayıcı"; color="#94A3B8"; p1[label="web/index.html\\nTek sayfa panel (Tailwind)"];}
   subgraph cluster_app{label="Servis: web/api.py (FastAPI)"; color="#94A3B8"; e1[label="Girdi doğrulama"]; e2[label="Oran hesabı ve sütun sırası"]; e3[label="Sabit %33 eşik"]; e4[label="Taksit hesabı"];}
   m1[label="kredi_modeli.joblib\\nÖn işleme + XGBoost",shape=cylinder]; m2[label="model_meta.json",shape=cylinder]; tr[label="web/egit.py (eğitim)"]; raw[label="credit_risk_dataset.csv",shape=cylinder];
   p1->e1[label="POST /api/what-if (JSON)"]; e1->e2->e3; e1->e4; e2->m1[label="tahmin",dir=both]; m2->e2; raw->tr; tr->m1; tr->m2; e3->p1[label="PD, durum, ödeme özeti",constraint=false];''',
 "4_veri_akisi": '''rankdir=LR; U[label="Banka çalışanı",fillcolor="#E2E8F0"]; p1[label="1.0 Doğrula",shape=circle]; p2[label="2.0 Oranı\\nhesapla",shape=circle]; p3[label="3.0 Tahmin et",shape=circle]; p4[label="4.0 Eşik ve\\nödeme özeti",shape=circle];
   d1[label="D1 Model dosyası",shape=cylinder]; U->p1[label="profil, koşullar"]; p1->U[label="hata"]; p1->p2[label="geçerli veri"]; p2->p3[label="10 özellik"]; d1->p3; p3->p4[label="PD"]; p4->U[label="durum, taksit, senaryo"];''',
 "5_ml_sureci": '''rankdir=TB; a[label="Ham veri 32.581 x 12"]; b[label="Tekrar ve hatalı kayıtları sil (32.409)"]; c[label="Faiz oranını çıkar, kredi/gelir oranını yeniden hesapla"]; d[label="Tabakalı ayrım %80 eğitim / %20 test"];
   e[label="Medyan, ölçekleme, one-hot (yalnız eğitimden)"]; f[label="Lojistik Regresyon, Random Forest, XGBoost"]; g[label="Test sonuçlarını karşılaştır"]; h[label="Maliyete göre eşik: 3:1, %33"]; i[label="Modeli ve meta bilgisini kaydet"]; a->b->c->d->e->f->g->h->i;''',
 "6_whatif": f'''a[label="Tutar, faiz veya vade değiştir"]; b[label="Girdi geçerli mi?",{Q}]; c[label="Hata mesajı"]; d[label="Kredi/gelir oranı = tutar / gelir"]; e[label="Aynı model ile PD tahmini"]; t[label="Taksit = anüite (tutar, faiz, vade)"];
   f[label="PD >= %33 ise RİSKLİ"]; g[label="Senaryo tablosuna yaz"]; a->b; b->c[label="Hayır"]; b->d[label="Evet"]; b->t; d->e->f->g; t->g;''',
 "7_optimizasyon": f'''a[label="500 - 35.000 $ arası 100 $ adım"]; c[label="Her tutar için PD tahmini"]; d[label="PD < %33 ?",{Q}]; e[label="Ele"]; f[label="Uygun listeye ekle"]; g[label="Liste boş mu?",{Q}]; h[label="Uygun tutar yok"]; i[label="En büyük uygun tutar"];
   a->c->d; d->e[label="Hayır"]; d->f[label="Evet"]; e->g; f->g; g->h[label="Evet"]; g->i[label="Hayır"];''',
}


def gantt():
    tasks = [("Gereksinim ve veri seti", "1. kişi", 1, 1), ("Temizlik ve EDA", "1. kişi", 2, 2), ("Özellik mühendisliği", "1.+2. kişi", 3, 1),
             ("LR ve XGBoost", "2. kişi", 3, 2), ("Kalibrasyon ve eşik", "2. kişi", 5, 1), ("What-If ve optimizasyon", "3. kişi", 5, 2),
             ("Risk haritası, puan, Monte Carlo", "3. kişi", 6, 2), ("Arayüz taslağı", "4. kişi", 2, 2), ("Arayüz entegrasyonu", "4. kişi", 5, 2),
             ("Test ve doğrulama", "4. kişi (herkes)", 7, 1), ("Rapor ve sunum", "Herkes", 7, 2)]
    colors = {"1": "#2563EB", "2": "#10B981", "3": "#F59E0B", "4": "#EF4444", "H": "#0F172A"}
    plt.figure(figsize=(10, 5))
    for i, (n, who, start, dur) in enumerate(tasks):
        plt.barh(i, dur, left=start - .5, color=colors[who[0]])
        plt.text(start - .5 + dur + .1, i, who, va="center", fontsize=8)
    plt.yticks(range(len(tasks)), [t[0] for t in tasks]); plt.gca().invert_yaxis()
    plt.xticks(range(1, 9), [f"Hafta {i}" for i in range(1, 9)]); plt.xlim(.5, 10); plt.title("8 haftalık Gantt şeması (önerilen)")
    plt.tight_layout(); plt.savefig(D / "8_gantt.png", dpi=160); plt.close()


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    for name, body in G.items():
        (D / f"{name}.dot").write_text(HEAD + body + "}", encoding="utf-8")
        subprocess.run(["dot", "-Tpng", str(D / f"{name}.dot"), "-o", str(D / f"{name}.png")], check=True)
    gantt()

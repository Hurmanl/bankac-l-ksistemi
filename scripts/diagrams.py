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
 "1_is_akisi": f'''rankdir=TB; a[label="Banka çalışanı başvuruyu girer"]; b[label="Geçerli mi?",{Q}]; c[label="Hata mesajı, düzeltme"];
   d[label="Kredi/gelir ve bağlı değişkenler"]; e[label="Model temerrüt olasılığını tahmin eder"]; f[label="Risk eşiğiyle karşılaştırma"];
   g[label="Risk ve nedenleri (SHAP)"]; h[label="Alternatif koşul gerekli mi?",{Q}]; i[label="What-If: aynı model, yeni girdi"];
   j[label="Eşiğe uygun en yüksek tutar"]; k[label="Öneriler ve varsayımlar"]; l[label="Nihai karar: banka çalışanı",fillcolor="#D1FAE5",color="#10B981"];
   a->b; b->c[label="Hayır"]; c->a; b->d[label="Evet"]; d->e->f->g->h; h->i[label="Evet"]; i->j->k->l; h->k[label="Hayır"];''',
 "2_use_case": '''rankdir=LR; U[label="Banka çalışanı",shape=box,fillcolor="#E2E8F0"]; S[label="Karar destek sistemi",fillcolor="#E2E8F0"]; M[label="ML modeli",fillcolor="#E2E8F0"];
   node[shape=ellipse]; u1[label="Başvuru girme"]; u2[label="Risk analizini görme"]; u3[label="Senaryo deneme"]; u4[label="Optimum tutarı arama"]; u5[label="Rapor alma"]; u6[label="Portföy simülasyonu"];
   v[label="Girdi doğrulama"]; t[label="Temerrüt olasılığı tahmini"]; x[label="Tahmini açıklama"];
   U->{u1 u2 u3 u4 u5 u6}[arrowhead=none]; u1->v[style=dashed,label="include"]; {u2 u3 u4}->t[style=dashed,label="include"]; u2->x[style=dashed,label="include"];
   v->S[arrowhead=none]; t->M[arrowhead=none]; x->M[arrowhead=none];''',
 "3_mimari": '''rankdir=TB; subgraph cluster_ui{label="Sunum katmanı (Streamlit)"; color="#94A3B8"; p1[label="Dashboard / Başvuru"]; p2[label="Risk / What-If / Harita"]; p3[label="Performans / Portföy / Rapor"];}
   subgraph cluster_app{label="Uygulama katmanı (kredi_risk)"; color="#94A3B8"; e[label="engine: doğrulama, senaryo, optimizasyon"]; mc[label="montecarlo"]; r[label="reporting"]; st[label="storage"];}
   subgraph cluster_m{label="Model katmanı"; color="#94A3B8"; fb[label="FeatureBuilder"]; rm[label="RiskModel: XGBoost + kalibrasyon + SHAP"];}
   db[label="SQLite",shape=cylinder]; art[label="Model paketi (joblib)",shape=cylinder]; raw[label="LendingClub CSV",shape=cylinder]; tr[label="scripts/train.py"];
   {p1 p2}->e; p3->mc; p3->r; e->fb->rm; st->db; p1->st; raw->tr->art->rm;''',
 "4_veri_akisi": '''rankdir=LR; U[label="Banka çalışanı",fillcolor="#E2E8F0"]; p1[label="1.0 Doğrula",shape=circle]; p2[label="2.0 Özellik üret",shape=circle]; p3[label="3.0 Tahmin et",shape=circle];
   p4[label="4.0 Açıkla / Simüle et",shape=circle]; d1[label="D1 Model paketi",shape=cylinder]; d2[label="D2 Analiz kayıtları",shape=cylinder];
   U->p1[label="başvuru"]; p1->U[label="hata"]; p1->p2[label="temiz veri"]; p2->p3[label="özellik vektörü"]; d1->p2; d1->p3; p3->p4[label="PD"]; p4->U[label="risk, neden, öneri"]; p3->d2; d2->U[label="özet"];''',
 "5_ml_sureci": '''rankdir=TB; a[label="Ham veri 396.030 x 27"]; b[label="Temizlik, sızıntılı sütunları çıkar"]; c[label="Tabakalı ayrım 70 / 15 / 15"]; d[label="Dönüşümleri yalnız eğitimden öğren"];
   e[label="LR, XGBoost, LightGBM eğit"]; f[label="Hiperparametre seçimi (eğitim içi dilim)"]; g[label="Platt kalibrasyonu + eşik taraması (doğrulama)"]; h[label="Son değerlendirme (test)"]; i[label="Model paketini kaydet"];
   a->b->c->d->f->e->g->h->i;''',
 "6_whatif": f'''a[label="Tutar / vade / gelir değiştir"]; b[label="Girdi geçerli mi?",{Q}]; c[label="Uyarı"]; d[label="DTI = eski DTI x eski gelir / yeni gelir\\nKredi/gelir, anapara yükü, bakiye/gelir"];
   e[label="Aynı model ile tahmin"]; f[label="Delta = (yeni PD - eski PD) x 100 puan"]; g[label="Gösterge, grafik, tabloyu güncelle"]; a->b; b->c[label="Hayır"]; b->d[label="Evet"]; d->e->f->g;''',
 "7_optimizasyon": f'''a[label="Min, maks, adım, vadeler, eşik"]; b[label="Tüm tutar x vade ızgarasını üret"]; c[label="Her kombinasyonda PD tahmini"]; d[label="Destek aralığında VE PD <= eşik ?",{Q}];
   e[label="Ele"]; f[label="Uygun listeye ekle"]; g[label="Liste boş mu?",{Q}]; h[label="'Uygun tutar bulunamadı'"]; i[label="En büyük tutar; eşitlikte en düşük PD"]; a->b->c->d; d->e[label="Hayır"]; d->f[label="Evet"]; e->g; f->g; g->h[label="Evet"]; g->i[label="Hayır"];''',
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

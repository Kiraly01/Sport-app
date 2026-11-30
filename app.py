# ============================================================
# DÁTUM SZERINTI SZŰRÉS ÉS IDŐRENDI RENDEZÉS
# ============================================================
hu_tz = pytz.timezone('Europe/Budapest')
mai_datum = datetime.now(hu_tz).strftime("%m.%d")

# 1. Mai meccsek szűrése
mai_premium = [t for t in premium if t['ido'].startswith(mai_datum)]
tobbi_premium = [t for t in premium if not t['ido'].startswith(mai_datum)]

# 2. Mai szimulált meccsek
mai_szimulalt = [t for t in szimulalt if t['ido'].startswith(mai_datum)]
tobbi_szimulalt = [t for t in szimulalt if not t['ido'].startswith(mai_datum)]

# 3. IDŐRENDI RENDEZÉS (Dátum és óra szerint növekvő sorrend)
mai_premium.sort(key=lambda x: x['ido'])
tobbi_premium.sort(key=lambda x: x['ido'])
mai_szimulalt.sort(key=lambda x: x['ido'])
tobbi_szimulalt.sort(key=lambda x: x['ido'])


# ============================================================
# 1. NAPI TOP 3 (A legbiztonságosabb VALÓS tippek - esély szerint)
# ============================================================
if mai_premium:
    # A TOP 3-hoz esély szerint rendezzük, hogy tényleg a legjobbak legyenek elöl
    top3_mai = sorted(mai_premium, key=lambda x: x['esely'], reverse=True)[:3]
    
    st.markdown("<h2 style='margin-top: 30px; color: #10b981;'>🔥 Napi TOP 3 Legbiztonságosabb Tipp</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #94a3b8;'>A legmagasabb valós eséllyel rendelkező mai mérkőzések. Tedd meg őket külön-külön!</p>", unsafe_allow_html=True)

    for i, t in enumerate(top3_mai, 1):
        stat_val = f"{t['p_stat']*100:.1f}%"
        
        html_card = f"""
        <div class="modern-card top3-card">
            <div class="top-card-header">
                <div>
                    <div class="top-card-title">{i}. {t['meccs']}</div>
                    <div style="color: #94a3b8; font-size: 0.9rem; margin-top: 5px;">📅 {t['ido']} | 🏆 {t['liga']}</div>
                </div>
                <div class="top-card-percent">{t['esely']*100:.1f}%</div>
            </div>
            <span class="tip-text" style="color: #10b981; font-size: 1.3rem; font-weight: 900;">👉 {t['tip']}</span>
            <div class="data-grid">
                <div class="data-item"><div class="data-label">Odds</div><div class="data-value">{t['odds']:.2f}</div></div>
                <div class="data-item"><div class="data-label">Várható Érték (EV)</div><div class="data-value" style="color: #10b981;">{t['ev']:+.1f}%</div></div>
                <div class="data-item"><div class="data-label">Piaci Esély</div><div class="data-value">{t['p_piac']*100:.1f}%</div></div>
                <div class="data-item"><div class="data-label">Valós Statisztika</div><div class="data-value">{stat_val}</div></div>
            </div>
            <div style="margin-top: 15px; display: flex; justify-content: space-between; align-items: center;">
                <span class="badge" style="background-color: #10b981;">VALÓS MODELL</span>
                <span style="font-size: 1.2rem; color: #10b981; font-weight: bold;">💰 Javasolt tét: {t['kelly']:,.0f} Ft</span>
            </div>
        </div>
        """
        st.markdown(html_card, unsafe_allow_html=True)
else:
    st.markdown("<div class='warn-box'>Ma nincs olyan meccs, ami elérte volna a 75%-os biztonsági küszöböt valós statisztikával.</div>", unsafe_allow_html=True)

# ============================================================
# 2. TOVÁBBI VALÓS TIPPEK (Ma - Időrendben)
# ============================================================
# Kivesszük a TOP 3-ba már bekerült meccseket, hogy ne legyenek duplikálva
top3_nevek = [t['meccs'] for t in top3_mai] if mai_premium else []
tobbi_top3_utan = [t for t in mai_premium if t['meccs'] not in top3_nevek]

if tobbi_top3_utan:
    st.markdown("<h3 style='margin-top: 30px; color: #3b82f6;'>📌 További Valós Tippek (Ma)</h3>", unsafe_allow_html=True)
    for t in tobbi_top3_utan:
        stat_val = f"{t['p_stat']*100:.1f}%"
        html_card = f"""
        <div class="modern-card top-card">
            <div class="top-card-header">
                <div><div class="top-card-title">{t['meccs']}</div><div style="color: #94a3b8; font-size: 0.9rem; margin-top: 5px;">📅 {t['ido']} | 🏆 {t['liga']}</div></div>
                <div class="top-card-percent">{t['esely']*100:.1f}%</div>
            </div>
            <span class="tip-text">👉 Tipp: {t['tip']}</span>
            <div class="data-grid">
                <div class="data-item"><div class="data-label">Odds</div><div class="data-value">{t['odds']:.2f}</div></div>
                <div class="data-item"><div class="data-label">Tét</div><div class="data-value" style="color: #10b981;">{t['kelly']:,.0f} Ft</div></div>
            </div>
        </div>
        """
        st.markdown(html_card, unsafe_allow_html=True)

# ============================================================
# 3. SZIMULÁLT TIPPEK (Ma - Időrendben)
# ============================================================
if mai_szimulalt:
    st.markdown("<h3 style='margin-top: 40px; color: #eab308;'>⚠️ Szimulált Statisztikás Tippek (Ma)</h3>", unsafe_allow_html=True)
    st.markdown("<div class='warn-box' style='padding: 10px; font-size: 0.9em;'>Ezeknél a meccseknél nincs valós statisztika, a piaci oddsokból lett becsülve a modell. Csak óvatosan!</div>", unsafe_allow_html=True)
    
    for t in mai_szimulalt:
        stat_val = f"{t['p_stat']*100:.1f}%"
        html_card = f"""
        <div class="modern-card szimulalt-card">
            <div class="top-card-header">
                <div><div class="top-card-title">{t['meccs']}</div><div style="color: #94a3b8; font-size: 0.9rem; margin-top: 5px;">📅 {t['ido']} | 🏆 {t['liga']}</div></div>
                <div class="top-card-percent" style="color: #eab308;">{t['esely']*100:.1f}%</div>
            </div>
            <span class="tip-text">👉 Tipp: {t['tip']}</span>
            <div style="margin-top: 10px; margin-bottom: 5px;"><span class="szimulalt-badge">SZIMULÁLT</span></div>
            <div class="data-grid">
                <div class="data-item"><div class="data-label">Odds</div><div class="data-value">{t['odds']:.2f}</div></div>
                <div class="data-item"><div class="data-label">Tét</div><div class="data-value" style="color: #eab308;">{t['kelly']:,.0f} Ft</div></div>
            </div>
        </div>
        """
        st.markdown(html_card, unsafe_allow_html=True)

# ============================================================
# 4. JÖVŐBELI MECCSEK (Időrendben)
# ============================================================
if tobbi_premium or tobbi_szimulalt:
    st.markdown("<h2 style='margin-top: 40px;'>📅 Következő Napok Tippjei</h2>", unsafe_allow_html=True)
    
    if tobbi_premium:
        st.markdown("<h3 style='color: #3b82f6;'>⭐ Valós Tippek (Jövőbeli)</h3>", unsafe_allow_html=True)
        for t in tobbi_premium:
            stat_val = f"{t['p_stat']*100:.1f}%"
            html_card = f"""
            <div class="modern-card top-card">
                <div class="top-card-header">
                    <div><div class="top-card-title">{t['meccs']}</div><div style="color: #94a3b8; font-size: 0.9rem; margin-top: 5px;">📅 {t['ido']} | 🏆 {t['liga']}</div></div>
                    <div class="top-card-percent">{t['esely']*100:.1f}%</div>
                </div>
                <span class="tip-text">👉 Tipp: {t['tip']}</span>
                <div class="data-grid">
                    <div class="data-item"><div class="data-label">Odds</div><div class="data-value">{t['odds']:.2f}</div></div>
                    <div class="data-item"><div class="data-label">Tét</div><div class="data-value" style="color: #10b981;">{t['kelly']:,.0f} Ft</div></div>
                </div>
            </div>
            """
            st.markdown(html_card, unsafe_allow_html=True)

    if tobbi_szimulalt:
        st.markdown("<h3 style='color: #eab308;'>⚠️ Szimulált Tippek (Jövőbeli)</h3>", unsafe_allow_html=True)
        for t in tobbi_szimulalt:
            html_card = f"""
            <div class="modern-card szimulalt-card">
                <div class="top-card-header">
                    <div><div class="top-card-title">{t['meccs']}</div><div style="color: #94a3b8; font-size: 0.9rem; margin-top: 5px;">📅 {t['ido']} | 🏆 {t['liga']}</div></div>
                    <div class="top-card-percent" style="color: #eab308;">{t['esely']*100:.1f}%</div>
                </div>
                <span class="tip-text">👉 Tipp: {t['tip']}</span>
                <div class="data-grid">
                    <div class="data-item"><div class="data-label">Odds</div><div class="data-value">{t['odds']:.2f}</div></div>
                    <div class="data-item"><div class="data-label">Tét</div><div class="data-value" style="color: #eab308;">{t['kelly']:,.0f} Ft</div></div>
                </div>
            </div>
            """
            st.markdown(html_card, unsafe_allow_html=True)

st.divider()
st.caption("Az app a napi legbiztonságosabb 3 valós tippet emeli ki. Nem befektetési tanács.")

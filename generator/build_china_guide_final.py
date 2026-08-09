from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
import requests, io, time, zipfile, base64, os

OUT=Path('generated_final'); OUT.mkdir(exist_ok=True)
CHUNK=Path('artifact_chunks'); CHUNK.mkdir(exist_ok=True)
NAVY='#0B2B59'; GOLD='#C78B2A'; CREAM='#FBF8F1'; WHITE='#FFFFFF'; RED='#A43E38'; GREEN='#2E6B4A'; MUTED='#6B7280'; PALE='#F6EFE4'
W=1400; H=2300
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n,b=False): return ImageFont.truetype(BOLD if b else FONT,n)

PHOTOS={
'21':('https://upload.wikimedia.org/wikipedia/commons/3/3f/Domestic_Check-In_Counters%2C_Fortaleza_Airport%2C_30-01-2026.jpg','Fortaleza Airport • check-in doméstico, 2026','Jcornelius • CC BY-SA 4.0'),
'22':('https://upload.wikimedia.org/wikipedia/commons/2/28/%C3%81rea_de_embarque_do_aeroporto_Gale%C3%A3o%2C_Rio_de_Janeiro%2C_maio_de_2025_%283%29.jpg','RIOgaleão • área de embarque, 2025','Fronteira • CC BY-SA 4.0'),
'23':('https://upload.wikimedia.org/wikipedia/commons/1/1e/Intl_%26_HK-MO-TW_Arrivals%2C_Terminal_3%2C_Guangzhou_Baiyun_International_Airport_20251221.jpg','Guangzhou Baiyun T3 • chegadas internacionais, 2025','Tim Wu • CC BY-SA 4.0'),
'24':('https://upload.wikimedia.org/wikipedia/commons/7/7e/Aerial_View%2C_Zone_B%2C_Canton_Fair_Complex_20230701-C.jpg','Canton Fair Complex • Zona B, 2023','Tim Wu • CC BY-SA 4.0'),
'25':('https://upload.wikimedia.org/wikipedia/commons/6/69/Canton_Tower_at_night_Guangzhou_2024_dllu.jpg','Canton Tower à noite • Guangzhou, 2024','Daniel Lu • Wikimedia Commons'),
'26':('https://upload.wikimedia.org/wikipedia/commons/4/47/Zhaoqing_Brewery_bottling_line_1999.jpg','Linha real de envase em Guangdong • referência industrial','Whoisgalt • CC BY-SA 3.0'),
'27':('https://upload.wikimedia.org/wikipedia/commons/d/d9/201706_Overview_of_Yiwu_International_Trading_Town.jpg','Yiwu International Trade City • vista real','MNXANL • CC BY-SA 4.0'),
'28':('https://upload.wikimedia.org/wikipedia/commons/6/64/Yiwu_International_Trade_Market_-_District_3%2C_Gate_67.jpg','Yiwu International Trade Market • District 3','Whisper of the heart • CC BY-SA 4.0'),
'29':('https://upload.wikimedia.org/wikipedia/commons/0/0d/Tourist_goods_in_Yiwu_International_Trade_Mart.jpg','Yiwu International Trade Mart • interior real','iamdanw • CC BY 2.0'),
'30':('https://upload.wikimedia.org/wikipedia/commons/b/b3/Guangzhou_Zhujiang_New_Town_20211029-07.jpg','Zhujiang New Town • Guangzhou','中少 • CC BY-SA 4.0'),
'31':('https://upload.wikimedia.org/wikipedia/commons/4/48/Pearl_River_Sightseeing_Boat_%28GZ_Fortune%29.jpg','Pearl River sightseeing boat • Guangzhou','TONY LU • CC BY-SA 4.0'),
'01':('https://upload.wikimedia.org/wikipedia/commons/6/6e/Beijing_Road%2C_Guangzhou.jpg','Beijing Road • Guangzhou','钉钉 • CC BY-SA 4.0'),
'02':('https://upload.wikimedia.org/wikipedia/commons/d/d4/CCP_Dongguan_Factory.jpg','Fábrica real em Dongguan • referência regional','Jole222 • CC BY-SA 4.0'),
'03':('https://upload.wikimedia.org/wikipedia/commons/c/cf/Guangzhou_Baiyun_International_Airport_Terminal_3_departure_deck_2025-12-13_%282%29.jpg','Guangzhou Baiyun T3 • partidas, 2025','Sun8908 • CC BY-SA 4.0'),
'04':('https://upload.wikimedia.org/wikipedia/commons/9/93/Dubai_Airport_1.jpg','Dubai International Airport • Terminal 3','Wikimedia Commons • fotografia real'),
'05':('https://upload.wikimedia.org/wikipedia/commons/e/e5/FORTALEZA_AIRPORT.jpg','Aeroporto de Fortaleza • chegada','Thais S Monteiro • CC BY-SA 4.0'),
}

DATA={
'21':('21/10','Fortaleza → Rio de Janeiro','Em trânsito • sem hotel','LATAM LA 3982 • FOR → GIG • saída 19h35',['Chegar ao FOR com antecedência para check-in e despacho.','Separar passaporte, remédios, cartões, carregadores e documentos internacionais.','Itens essenciais permanecem na bagagem de mão.'],'AMBAAR Club FOR • área doméstica após segurança, próximo ao portão 8 • conforme elegibilidade.','Lanche/jantar leve no aeroporto ou a bordo.','Nenhum • iniciar a viagem descansado.','Passagem confirmada • despesas variáveis não consolidadas'),
'22':('22/10','Rio de Janeiro → Dubai','Em trânsito • a bordo','Emirates EK 248 • GIG → DXB • saída 03h30',['Conexão de madrugada no RIOgaleão.','Embarque internacional no Terminal 2.','Conferir bagagem etiquetada até Guangzhou e usar o voo para sono e adaptação ao fuso.'],'Plaza Premium Lounge • T2 internacional • conforme cartão/programa e regra vigente.','Refeições a bordo + lounge; hidratação prioritária.','Nenhum • descanso.','Passagem confirmada • despesas variáveis não consolidadas'),
'23':('23/10','Dubai → Guangzhou • chegada 22h','Sofitel Guangzhou Sunrich','Emirates EK 362 • DXB → CAN • 10h15 • chegada 22h00',['Conexão no Terminal 3 de Dubai.','Voo de longo curso para Guangzhou.','Chegada 22h • imigração • bagagem • transfer • check-in.'],'Dubai T3 • Marhaba no concourse do portão (A/B/C) • conforme elegibilidade.','Refeições a bordo; lanche leve após check-in.','Nenhum • dormir cedo.','Estimativa do dia: ¥1.480 • R$1.184'),
'24':('24/10','Guangzhou • Canton Fair Fase 2','Sofitel Guangzhou Sunrich','Hotel ↔ Canton Fair • transporte local',['09h30–18h • mapeamento inicial de fornecedores.','Registrar fabricante x trading, aplicação, MOQ, preço, amostra e prazo.','Priorizar embalagens, componentes e itens aderentes à operação.'],'','Almoço: Canton Fair Área B. Jantar: Le Chinois (Sofitel).','Noite tranquila.','Estimativa do dia: ¥1.360 • R$1.088'),
'25':('25/10','Guangzhou • Canton Fair Fase 2','Sofitel Guangzhou Sunrich','Hotel ↔ Canton Fair • transporte local',['Revisitar fornecedores pré-selecionados.','Comparar especificação, MOQ, personalização, preço, prazo e amostras.','Classificar fornecedores A/B/C e fechar pendências técnicas.'],'','Almoço na feira. Jantar: Taste Soar / Da Tou Hui.','20h–22h • Huacheng Square + Zhujiang New Town + Canton Tower (exterior).','Estimativa do dia: ¥1.330 • R$1.064'),
'26':('26/10','Guangzhou / Foshan • visitas industriais','Sofitel Guangzhou Sunrich','Deslocamentos terrestres conforme confirmação das fábricas',['Duas visitas previstas: automação/processo + pouch/refil.','Checar capacidade, velocidade, setups, perdas, limpeza, segurança e qualidade.','Perguntar sobre peças, assistência, instalação, treinamento, prazo e custo total.'],'','Almoço técnico próximo às fábricas. Jantar: BingSheng Mansion.','Nenhum • dia técnico.','Estimativa do dia: ¥1.400 • R$1.120'),
'27':('27/10','Guangzhou → Yiwu','Mercure Yiwu International Trade City','MODAL A DEFINIR PELO GRUPO — não tratar como voo confirmado',['Manhã: revisitar somente fornecedores com pendência concreta.','Fechar cotações, amostras, MOQ, personalização e contatos de exportação.','Deslocar para Yiwu e organizar plano dos dias 28–29.'],'Se o modal for aéreo, confirmar lounge do aeroporto efetivamente usado; YIW somente de forma condicional.','Almoço rápido antes do deslocamento. Jantar: Sultan Turkish Restaurant.','Descanso após chegada.','Estimativa do dia: ¥2.505 • R$2.004'),
'28':('28/10','Yiwu • mercado e fornecedores','Mercure Yiwu International Trade City','Deslocamentos locais / Yiwu International Trade City',['Buscar bombas, gatilhos, tampas, válvulas, pouches e componentes.','Avaliar mopas, refis, microfibras, escovas, kits e UnoLar Home.','Registrar fabricante x trading, material, rosca/dosagem, MOQ, personalização e cubagem.'],'','Almoço no food court. Jantar: Santing Road Night Market.','20h–22h30 • night market: espetinhos, dumplings, noodles e chá.','Estimativa do dia: ¥785 • R$628'),
'29':('29/10','Yiwu • bases e semiacabados','Mercure Yiwu International Trade City','Deslocamentos locais / reuniões no mercado e entorno',['Buscar bases, concentrados, sistemas pré-formulados e semiacabados.','Confirmar composição/faixa, teor ativo, rendimento, estabilidade, documentação e validade.','Separar fabricante de distribuidor; levantar MOQ, private label, amostra e testes.'],'','Almoço: City Bistro. Jantar: Bosphorus Turkish Restaurant.','Noite de recuperação.','Estimativa do dia: ¥965 • R$772'),
'30':('30/10','Yiwu → Guangzhou','Guangzhou Marriott Hotel Tianhe','MODAL A DEFINIR PELO GRUPO — manter margem para check-in',['Fechar pendências, amostras, propostas e contatos em Yiwu.','Separar itens que exigem validação técnica, comercial ou regulatória.','Retornar a Guangzhou e fazer check-in no Marriott Tianhe.'],'Se houver voo, lounge somente após confirmação de aeroporto, terminal e programa.','Almoço no deslocamento. Jantar: Man Ho / Marriott Tianhe.','Tianhe + Grandview Mall • caminhada leve, lojas e cafés.','Estimativa do dia: ¥3.190 • R$2.552'),
'31':('31/10','Guangzhou • Canton Fair Fase 3','Guangzhou Marriott Hotel Tianhe','Hotel ↔ Canton Fair • transporte local',['09h30–18h • higiene, lavanderia, pet e OEM/ODM.','Comparar capacidade fabril, MOQ, certificações, personalização e embalagem.','Separar oportunidades imediatas de itens que exigem desenvolvimento.'],'','Almoço rápido na feira. Jantar: Guangzhou Restaurant.','20h30–22h • Pearl River Night Cruise.','Estimativa do dia: ¥1.700 • R$1.360'),
'01':('01/11','Guangzhou • Canton Fair Fase 3','Guangzhou Marriott Hotel Tianhe','Hotel ↔ Canton Fair • transporte local',['Aprofundar somente fornecedores com aderência comprovada.','Fechar amostras, preços, MOQ, prazos, documentação e próximos passos.','Organizar ranking final por categoria.'],'','Almoço rápido na feira. Jantar: Tao Tao Ju — Beijing Road.','19h30–22h • Beijing Road: caminhada, compras e sobremesa.','Estimativa do dia: ¥1.350 • R$1.080'),
'02':('02/11','Dongguan • fábricas','Guangzhou Marriott Hotel Tianhe','Guangzhou ↔ Dongguan • deslocamento terrestre',['Visitas previstas: Resun Auway + UFine/Lwash, sujeitas à confirmação final.','Auditar linha, qualidade, produtividade, automação, manutenção e rastreabilidade.','Registrar evidências, riscos, responsáveis e pendências.'],'','Almoço técnico próximo à fábrica. Jantar leve no retorno.','Nenhum.','Estimativa do dia: ¥1.400 • R$1.120'),
'03':('03/11','Guangzhou • fechamento + aeroporto','Guangzhou Marriott Hotel Tianhe • checkout','Transfer ao CAN T3 à noite • EK363 parte 00h15 de 04/11',['Consolidar reuniões finais, amostras, cotações e pendências.','Separar bagagem despachada x itens essenciais e documentos.','Chegar cedo ao CAN T3 para check-in internacional e lounge.'],'L35 Lounge • CAN T3 internacional • conforme DragonPass/cartão/programa e regra vigente.','Almoço de negócios. Jantar/lanche no aeroporto ou lounge.','Nenhum • voo 00h15.','Estimativa do dia: ¥560 • R$448'),
'04':('04/11','Guangzhou → Dubai → Rio → Fortaleza','Em trânsito','EK363 CAN→DXB 00h15 • EK247 DXB→GIG 08h05 • G3 2058 GIG→FOR 21h35',['00h15 • Guangzhou → Dubai.','08h05 • Dubai → Rio de Janeiro.','21h35 • Rio de Janeiro → Fortaleza.'],'Dubai T3: Marhaba conforme concourse. GIG: lounge doméstica conforme elegibilidade/horário.','Refeições a bordo + lounges nas conexões.','Nenhum • descanso e hidratação.','Passagens confirmadas • despesas variáveis não consolidadas'),
'05':('05/11','Fortaleza • chegada 00h50','Casa / descanso','Chegada prevista do G3 2058 às 00h50',['Desembarque e retirada de bagagem.','Separar amostras e documentos para triagem posterior.','Reservar período de recuperação; evitar reunião pela manhã.'],'','Alimentação conforme necessidade após a chegada.','Descanso.','Sem custo diário consolidado no material-base'),
}
PAGES=[('1','21–23/10',['21','22','23']),('2','24–26/10',['24','25','26']),('3','27–29/10',['27','28','29']),('4','30/10–01/11',['30','31','01']),('5','02–05/11',['02','03','04','05'])]

def fetch(key):
    url,_,_=PHOTOS[key]
    for i in range(5):
        try:
            r=requests.get(url,timeout=90,headers={'User-Agent':'Mozilla/5.0 ChinaGuide/1.0'}); r.raise_for_status()
            return Image.open(io.BytesIO(r.content)).convert('RGB')
        except Exception as e:
            if i==4: raise
            time.sleep(2+i*2)

def fit(im,w,h): return ImageOps.fit(im,(w,h),Image.Resampling.LANCZOS)
def wrap(draw,text,font,maxw):
    out=[]; line=''
    for word in text.split():
        t=(line+' '+word).strip()
        if draw.textbbox((0,0),t,font=font)[2] <= maxw: line=t
        else:
            if line: out.append(line)
            line=word
    if line: out.append(line)
    return out

def draw_lines(draw,x,y,text,font,fill,maxw,spacing=4,max_lines=None):
    lines=wrap(draw,text,font,maxw)
    if max_lines and len(lines)>max_lines:
        lines=lines[:max_lines]
        last=lines[-1]
        while draw.textbbox((0,0),last+'…',font=font)[2] > maxw and last:
            last=last[:-1]
        lines[-1]=last+'…'
    for line in lines:
        draw.text((x,y),line,font=font,fill=fill); y += font.size+spacing
    return y

def card(im,draw,key,x,y,w,h):
    draw.rounded_rectangle((x,y,x+w,y+h),radius=24,fill=WHITE,outline='#D6DEE9',width=3)
    px=x+24; py=y+24; pw=410; ph=h-48
    photo=fit(fetch(key),pw,ph-84); im.paste(photo,(px,py))
    draw.rectangle((px,py+ph-84,px+pw,py+ph),fill=NAVY)
    cap=PHOTOS[key][1]; credit=PHOTOS[key][2]
    yy=draw_lines(draw,px+14,py+ph-72,'FOTO REAL • '+cap,F(15,True),WHITE,pw-28,2,2)
    draw_lines(draw,px+14,yy+2,credit,F(11),GOLD,pw-28,2,1)
    date,title,hotel,transport,agenda,vip,meals,leisure,cost=DATA[key]
    tx=px+pw+28; tw=w-(tx-x)-28; ty=y+24
    draw.rounded_rectangle((tx,ty,tx+120,ty+48),radius=12,fill=NAVY)
    draw.text((tx+60,ty+24),date,font=F(22,True),fill=WHITE,anchor='mm')
    draw_lines(draw,tx+138,ty+1,title,F(22,True),NAVY,tw-138,3,2); ty+=60
    def sec(lbl,val,fs=14,bold=False,color=NAVY,space=6,maxlines=2):
        nonlocal ty
        draw.text((tx,ty),lbl,font=F(12,True),fill=GOLD); ty+=17
        ty=draw_lines(draw,tx,ty,val,F(fs,bold),color,tw,2,maxlines)+space
    sec('HOTEL',hotel,14,False,NAVY,5,2)
    sec('VOO / TRANSPORTE',transport,13,True,RED if 'MODAL A DEFINIR' in transport else NAVY,6,3)
    draw.text((tx,ty),'AGENDA',font=F(12,True),fill=GOLD); ty+=18
    for a in agenda:
        ty=draw_lines(draw,tx+11,ty,'• '+a,F(12),NAVY,tw-11,2,2)+2
    if vip:
        ty+=2
        draw.rounded_rectangle((tx-4,ty-3,tx+tw,ty+64),radius=10,fill='#FFF7E7',outline='#E2B65D',width=1)
        draw.text((tx+8,ty+5),'SALA VIP',font=F(11,True),fill=GOLD)
        draw_lines(draw,tx+8,ty+22,vip,F(11,True),NAVY,tw-16,2,2)
        ty+=72
    sec('ALIMENTAÇÃO',meals,12,False,NAVY,4,2)
    sec('LAZER',leisure,12,False,GREEN,4,2)
    draw.rounded_rectangle((tx,y+h-70,tx+tw,y+h-22),radius=10,fill=NAVY)
    draw_lines(draw,tx+12,y+h-58,cost,F(13,True),WHITE,tw-24,1,2)

def page(part,rng,days):
    im=Image.new('RGB',(W,H),CREAM); d=ImageDraw.Draw(im)
    d.line((42,50,290,50),fill=GOLD,width=3); d.line((42,50,42,120),fill=GOLD,width=3)
    d.line((1358,50,1110,50),fill=GOLD,width=3); d.line((1358,50,1358,120),fill=GOLD,width=3)
    d.text((700,61),'Missão China 2026',font=F(47,True),fill=NAVY,anchor='mm')
    d.text((700,108),'GUIA VISUAL REAL • roteiro operacional • salas VIP • valores por pessoa',font=F(18,True),fill=GOLD,anchor='mm')
    d.rounded_rectangle((500,135,900,182),radius=15,fill=NAVY,outline=GOLD,width=2)
    d.text((700,158),f'PARTE {part} DE 5 • {rng}',font=F(18,True),fill=WHITE,anchor='mm')
    top=205; footer=88; gap=18; n=len(days); ch=(H-top-footer-gap*(n-1))//n; y=top
    for k in days:
        card(im,d,k,24,y,W-48,ch); y+=ch+gap
    fy=H-74; d.line((48,fy,1352,fy),fill=GOLD,width=2)
    d.text((48,fy+14),'Somente fotografias reais. Fotos industriais genéricas são identificadas como referência e não como fornecedor confirmado.',font=F(11),fill=MUTED)
    d.text((48,fy+34),'Salas VIP dependem de cartão/programa, terminal, portão e regras vigentes. Guangzhou ↔ Yiwu: modal a definir no V6 FINAL.',font=F(11),fill=MUTED)
    out=OUT/f'Missao_China_2026_REAL_Parte_{part}.jpg'; im.save(out,'JPEG',quality=77,optimize=True,progressive=True); print(out, out.stat().st_size)

for p,r,ds in PAGES: page(p,r,ds)
with open(OUT/'CREDITOS.txt','w',encoding='utf-8') as f:
    f.write('MISSÃO CHINA 2026 — FOTOS REAIS E CRÉDITOS\n\n')
    for k,(url,cap,cr) in PHOTOS.items(): f.write(f'{k}: {cap}\n{cr}\n{url}\n\n')

zip_path=Path('missao_china_2026_final.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()): z.write(p,p.name)
raw=base64.b64encode(zip_path.read_bytes()).decode('ascii')
chunk_size=90000
for p in CHUNK.glob('chunk_*.txt'): p.unlink()
for i in range(0,len(raw),chunk_size):
    (CHUNK/f'chunk_{i//chunk_size:03d}.txt').write_text(raw[i:i+chunk_size],encoding='ascii')
(CHUNK/'manifest.txt').write_text(f'zip_bytes={zip_path.stat().st_size}\nbase64_chars={len(raw)}\nchunks={(len(raw)+chunk_size-1)//chunk_size}\n',encoding='utf-8')
print('zip',zip_path.stat().st_size,'chunks',(len(raw)+chunk_size-1)//chunk_size)

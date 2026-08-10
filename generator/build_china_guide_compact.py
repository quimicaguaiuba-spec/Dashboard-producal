from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
from urllib.parse import quote
import requests, io, time

OUT = Path('generated_compact'); OUT.mkdir(exist_ok=True)
NAVY='#0B2B59'; GOLD='#C78B2A'; CREAM='#FBF8F1'; WHITE='#FFFFFF'; MUTED='#667085'; RED='#A43E38'; GREEN='#2E6B4A'
W,H=1400,2300
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n,b=False): return ImageFont.truetype(BOLD if b else FONT,n)

def commons(fn):
    return 'https://commons.wikimedia.org/wiki/Special:Redirect/file/'+quote(fn,safe='')

P={
'21':('Domestic Check-In Counters, Fortaleza Airport, 30-01-2026.jpg','Fortaleza Airport • check-in doméstico, 2026','Jcornelius • CC BY-SA 4.0'),
'22':('Área de embarque do aeroporto Galeão, Rio de Janeiro, maio de 2025 (3).jpg','RIOgaleão • área de embarque, 2025','Fronteira • CC BY-SA 4.0'),
'23':('Intl & HK-MO-TW Arrivals, Terminal 3, Guangzhou Baiyun International Airport 20251221.jpg','Guangzhou Baiyun T3 • chegadas internacionais, 2025','Tim Wu • CC BY-SA 4.0'),
'24':('Aerial View, Zone B, Canton Fair Complex 20230701-C.jpg','Canton Fair Complex • Zona B, 2023','Tim Wu • CC BY-SA 4.0'),
'25':('Canton Tower at night Guangzhou 2024 dllu.jpg','Canton Tower à noite • Guangzhou, 2024','Daniel Lu • Wikimedia Commons'),
'26':('Zhaoqing Brewery bottling line 1999.jpg','Linha real de envase em Guangdong • referência industrial','Whoisgalt • CC BY-SA 3.0'),
'27':('201706 Overview of Yiwu International Trading Town.jpg','Yiwu International Trade City • vista geral','MNXANL • CC BY-SA 4.0'),
'28':('Yiwu International Trade Market - District 3, Gate 67.jpg','Yiwu International Trade Market • District 3','Whisper of the heart • CC BY-SA 4.0'),
'29':('Tourist goods in Yiwu International Trade Mart.jpg','Yiwu International Trade Mart • interior real','iamdanw • CC BY 2.0'),
'30':('Guangzhou Zhujiang New Town 20211029-07.jpg','Zhujiang New Town • Guangzhou','中少 • CC BY-SA 4.0'),
'31':('Pearl River Sightseeing Boat (GZ Fortune).jpg','Pearl River sightseeing boat • Guangzhou','TONY LU • CC BY-SA 4.0'),
'01':('Beijing Road, Guangzhou.jpg','Beijing Road • Guangzhou','钉钉 • CC BY-SA 4.0'),
'02':('CCP Dongguan Factory.jpg','Fábrica real em Dongguan • referência regional','Jole222 • CC BY-SA 4.0'),
'03':('Guangzhou Baiyun International Airport Terminal 3 departure deck 2025-12-13 (2).jpg','Guangzhou Baiyun T3 • partidas, 2025','Sun8908 • CC BY-SA 4.0'),
'04':('Dubai Airport 1.jpg','Dubai International Airport • Terminal 3','Wikimedia Commons • fotografia real'),
'05':('FORTALEZA AIRPORT.jpg','Aeroporto de Fortaleza • chegada','Thais S Monteiro • CC BY-SA 4.0')
}

D={
'21':('21/10','Fortaleza → Rio de Janeiro','Em trânsito • sem hotel','LATAM LA 3982 • FOR → GIG • 19h35',['Chegar ao FOR com antecedência para check-in e despacho.','Separar passaporte, remédios, cartões, carregadores e documentos internacionais.','Itens essenciais permanecem na bagagem de mão.'],'AMBAAR Club FOR • após segurança, próximo ao portão 8 • conforme elegibilidade.','Lanche/jantar leve no aeroporto ou a bordo.','Nenhum • iniciar a viagem descansado.','Passagem confirmada • despesas variáveis não consolidadas'),
'22':('22/10','Rio de Janeiro → Dubai','Em trânsito • a bordo','Emirates EK 248 • GIG → DXB • 03h30',['Conexão de madrugada no RIOgaleão.','Embarque internacional no Terminal 2.','Conferir bagagem etiquetada até Guangzhou e usar o voo para sono e adaptação ao fuso.'],'Plaza Premium Lounge • T2 internacional • conforme cartão/programa e regra vigente.','Refeições a bordo + lounge; hidratação prioritária.','Nenhum • descanso.','Passagem confirmada • despesas variáveis não consolidadas'),
'23':('23/10','Dubai → Guangzhou • chegada 22h','Sofitel Guangzhou Sunrich','Emirates EK 362 • DXB → CAN • 10h15 • chegada 22h00',['Conexão no Terminal 3 de Dubai.','Voo de longo curso para Guangzhou.','Chegada 22h • imigração • bagagem • transfer • check-in.'],'Dubai T3 • Marhaba no concourse do portão (A/B/C) • conforme elegibilidade.','Refeições a bordo; lanche leve após check-in.','Nenhum • dormir cedo.','Estimativa do dia: ¥1.480 • R$1.184'),
'24':('24/10','Guangzhou • Canton Fair Fase 2','Sofitel Guangzhou Sunrich','Hotel ↔ Canton Fair • transporte local',['09h30–18h • mapeamento inicial de fornecedores.','Registrar fabricante x trading, aplicação, MOQ, preço, amostra e prazo.','Priorizar embalagens, componentes e itens aderentes à operação.'],'','Almoço: Canton Fair Área B. Jantar: Le Chinois (Sofitel).','Noite tranquila.','Estimativa do dia: ¥1.360 • R$1.088'),
'25':('25/10','Guangzhou • Canton Fair Fase 2','Sofitel Guangzhou Sunrich','Hotel ↔ Canton Fair • transporte local',['Revisitar fornecedores pré-selecionados.','Comparar especificação, MOQ, personalização, preço, prazo e amostras.','Classificar fornecedores A/B/C e fechar pendências técnicas.'],'','Almoço na feira. Jantar: Taste Soar / Da Tou Hui.','19h30–22h • Huacheng Square + Zhujiang New Town + Canton Tower (exterior).','Estimativa do dia: ¥1.330 • R$1.064'),
'26':('26/10','Guangzhou / Foshan • visitas industriais','Sofitel Guangzhou Sunrich','Deslocamentos terrestres conforme confirmação das fábricas',['Duas visitas previstas: automação/processo + pouch/refil.','Checar capacidade, velocidade, setups, perdas, limpeza, segurança e qualidade.','Perguntar sobre peças, assistência, instalação, treinamento, prazo e custo total.'],'','Almoço técnico próximo às fábricas. Jantar: BingSheng Mansion.','Nenhum • dia técnico.','Estimativa do dia: ¥1.400 • R$1.120'),
'27':('27/10','Guangzhou → Yiwu','Mercure Yiwu International Trade City','MODAL A DEFINIR PELO GRUPO — não tratar como voo confirmado',['Manhã: revisitar somente fornecedores com pendência concreta.','Fechar cotações, amostras, MOQ, personalização e contatos de exportação.','Deslocar para Yiwu e organizar plano dos dias 28–29.'],'Se o modal for aéreo, confirmar lounge do aeroporto efetivamente usado; YIW somente de forma condicional.','Almoço rápido antes do deslocamento. Jantar: Sultan Turkish Restaurant.','Descanso após chegada.','Estimativa do dia: ¥2.505 • R$2.004'),
'28':('28/10','Yiwu • mercado e fornecedores','Mercure Yiwu International Trade City','Deslocamentos locais / Yiwu International Trade City',['Buscar bombas, gatilhos, tampas, válvulas, pouches e componentes.','Avaliar mopas, refis, microfibras, escovas, kits e UnoLar Home.','Registrar fabricante x trading, material, MOQ, personalização e cubagem.'],'','Almoço no food court. Jantar: Santing Road Night Market.','20h–22h30 • Santing Road Night Market.','Estimativa do dia: ¥785 • R$628'),
'29':('29/10','Yiwu • bases e semiacabados','Mercure Yiwu International Trade City','Deslocamentos locais / reuniões no mercado e entorno',['Buscar bases, concentrados, sistemas pré-formulados e semiacabados.','Confirmar composição/faixa, teor ativo, rendimento, estabilidade, documentação e validade.','Separar fabricante de distribuidor; levantar MOQ, private label, amostra e testes.'],'','Almoço: City Bistro. Jantar: Bosphorus Turkish Restaurant.','Noite de recuperação.','Estimativa do dia: ¥965 • R$772'),
'30':('30/10','Yiwu → Guangzhou','Guangzhou Marriott Hotel Tianhe','MODAL A DEFINIR PELO GRUPO — manter margem para check-in',['Fechar pendências, amostras, propostas e contatos em Yiwu.','Separar itens que exigem validação técnica, comercial ou regulatória.','Retornar a Guangzhou e fazer check-in no Marriott Tianhe.'],'Se houver voo, lounge somente após confirmação de aeroporto, terminal e programa.','Almoço no deslocamento. Jantar: Man Ho / Marriott Tianhe.','19h30–21h30 • Tianhe + Grandview Mall, se houver disposição.','Estimativa do dia: ¥3.190 • R$2.552'),
'31':('31/10','Guangzhou • Canton Fair Fase 3','Guangzhou Marriott Hotel Tianhe','Hotel ↔ Canton Fair • transporte local',['09h30–18h • higiene, lavanderia, pet e OEM/ODM.','Comparar capacidade fabril, MOQ, certificações, personalização e embalagem.','Separar oportunidades imediatas de itens que exigem desenvolvimento.'],'','Almoço rápido na feira. Jantar: Guangzhou Restaurant.','20h30–22h • Pearl River Night Cruise.','Estimativa do dia: ¥1.700 • R$1.360'),
'01':('01/11','Guangzhou • Canton Fair Fase 3','Guangzhou Marriott Hotel Tianhe','Hotel ↔ Canton Fair • transporte local',['Aprofundar somente fornecedores com aderência comprovada.','Fechar amostras, preços, MOQ, prazos, documentação e próximos passos.','Organizar ranking final por categoria.'],'','Almoço rápido na feira. Jantar: Tao Tao Ju — Beijing Road.','19h30–22h • Beijing Road.','Estimativa do dia: ¥1.350 • R$1.080'),
'02':('02/11','Guangdong / Dongguan • visitas técnicas','Guangzhou Marriott Hotel Tianhe','Deslocamento terrestre',['Visitas técnicas focadas em matérias-primas, bases, automação e embalagem flexível.','Auditar linha, qualidade, produtividade, manutenção e rastreabilidade.','Registrar evidências, riscos, responsáveis e pendências.'],'','Almoço técnico próximo à fábrica. Jantar leve no retorno.','Nenhum.','Estimativa do dia: ¥1.400 • R$1.120'),
'03':('03/11','Guangzhou • fechamento + aeroporto','Guangzhou Marriott Hotel Tianhe • checkout','Transfer ao CAN T3 à noite • EK363 parte 00h15 de 04/11',['Consolidar reuniões finais, amostras, cotações e pendências.','Separar bagagem despachada x itens essenciais e documentos.','Chegar cedo ao CAN T3 para check-in internacional e lounge.'],'L35 Lounge • CAN T3 internacional • conforme DragonPass/cartão/programa e regra vigente.','Almoço de negócios. Jantar/lanche no aeroporto ou lounge.','Nenhum • voo 00h15.','Estimativa do dia: ¥560 • R$448'),
'04':('04/11','Guangzhou → Dubai → Rio → Fortaleza','Em trânsito','EK363 CAN→DXB 00h15 • EK247 DXB→GIG 08h05 • G3 2058 GIG→FOR 21h35',['00h15 • Guangzhou → Dubai.','08h05 • Dubai → Rio de Janeiro.','21h35 • Rio de Janeiro → Fortaleza.'],'Dubai T3: Marhaba conforme concourse. GIG: lounge doméstica conforme elegibilidade/horário.','Refeições a bordo + lounges nas conexões.','Nenhum • descanso e hidratação.','Passagens confirmadas • despesas variáveis não consolidadas'),
'05':('05/11','Fortaleza • chegada 00h50','Casa / descanso','Chegada prevista do G3 2058 às 00h50',['Desembarque e retirada de bagagem.','Separar amostras e documentos para triagem posterior.','Reservar período de recuperação; evitar reunião pela manhã.'],'','Alimentação conforme necessidade após a chegada.','Descanso.','Sem custo diário consolidado no material-base')
}
PAGES=[('1','21–23/10',['21','22','23']),('2','24–26/10',['24','25','26']),('3','27–29/10',['27','28','29']),('4','30/10–01/11',['30','31','01']),('5','02–05/11',['02','03','04','05'])]

session=requests.Session(); session.headers.update({'User-Agent':'QuimicaGuaiuba-ChinaGuide/1.0 business travel document'})
cache={}
def getimg(key):
    if key in cache: return cache[key]
    url=commons(P[key][0]); err=None
    for attempt in range(5):
        try:
            time.sleep(12)
            r=session.get(url,timeout=90,allow_redirects=True); r.raise_for_status()
            im=Image.open(io.BytesIO(r.content)).convert('RGB'); im.thumbnail((1500,1500)); cache[key]=im; return im
        except Exception as e:
            err=e; print('retry',key,attempt+1,e); time.sleep(12+attempt*6)
    raise RuntimeError(f'Falha ao baixar foto real {key}: {err}')

def wrap(draw,text,font,maxw):
    lines=[]; cur=''
    for word in text.split():
        test=(cur+' '+word).strip()
        if draw.textbbox((0,0),test,font=font)[2] <= maxw: cur=test
        else:
            if cur: lines.append(cur)
            cur=word
    if cur: lines.append(cur)
    return lines

def text(draw,x,y,s,font,fill,maxw,spacing=3,max_lines=None):
    lines=wrap(draw,s,font,maxw)
    if max_lines and len(lines)>max_lines: lines=lines[:max_lines]
    for line in lines:
        draw.text((x,y),line,font=font,fill=fill); y+=font.size+spacing
    return y

def draw_card(canvas,draw,key,x,y,w,h):
    draw.rounded_rectangle((x,y,x+w,y+h),radius=24,fill=WHITE,outline='#D6DEE9',width=3)
    px=x+22; py=y+22; pw=390; ph=h-44
    photo=ImageOps.fit(getimg(key),(pw,ph-80),Image.Resampling.LANCZOS)
    canvas.paste(photo,(px,py)); draw.rectangle((px,py+ph-80,px+pw,py+ph),fill=NAVY)
    yy=text(draw,px+12,py+ph-68,'FOTO REAL • '+P[key][1],F(14,True),WHITE,pw-24,2,2)
    text(draw,px+12,yy+1,P[key][2],F(10),GOLD,pw-24,1,1)
    date,title,hotel,transport,agenda,vip,meals,leisure,cost=D[key]
    tx=px+pw+26; tw=w-(tx-x)-24; ty=y+22
    draw.rounded_rectangle((tx,ty,tx+112,ty+46),radius=11,fill=NAVY)
    draw.text((tx+56,ty+23),date,font=F(20,True),fill=WHITE,anchor='mm')
    text(draw,tx+128,ty+1,title,F(20,True),NAVY,tw-128,2,2); ty+=58
    for label,val,fs,color,lines in [('HOTEL',hotel,13,NAVY,2),('VOO / TRANSPORTE',transport,12,RED if 'MODAL A DEFINIR' in transport else NAVY,3)]:
        draw.text((tx,ty),label,font=F(11,True),fill=GOLD); ty+=16
        ty=text(draw,tx,ty,val,F(fs,True if label.startswith('VOO') else False),color,tw,2,lines)+5
    draw.text((tx,ty),'AGENDA',font=F(11,True),fill=GOLD); ty+=17
    for a in agenda:
        ty=text(draw,tx+10,ty,'• '+a,F(11),NAVY,tw-10,1,2)+1
    if vip:
        ty+=3; draw.text((tx,ty),'SALA VIP',font=F(11,True),fill=GOLD); ty+=16
        ty=text(draw,tx,ty,vip,F(10,True),NAVY,tw,1,3)+4
    draw.text((tx,ty),'ALIMENTAÇÃO',font=F(11,True),fill=GOLD); ty+=16
    ty=text(draw,tx,ty,meals,F(10),NAVY,tw,1,2)+4
    draw.text((tx,ty),'LAZER',font=F(11,True),fill=GOLD); ty+=16
    text(draw,tx,ty,leisure,F(10),GREEN,tw,1,2)
    draw.rounded_rectangle((tx,y+h-62,tx+tw,y+h-20),radius=9,fill=NAVY)
    text(draw,tx+10,y+h-52,cost,F(11,True),WHITE,tw-20,1,2)

def render(part,rng,days):
    im=Image.new('RGB',(W,H),CREAM); d=ImageDraw.Draw(im)
    d.text((700,52),'Missão China 2026',font=F(44,True),fill=NAVY,anchor='mm')
    d.text((700,94),'GUIA VISUAL REAL • roteiro operacional • fotos públicas/licenciadas',font=F(17,True),fill=GOLD,anchor='mm')
    d.rounded_rectangle((505,122,895,168),radius=14,fill=NAVY,outline=GOLD,width=2)
    d.text((700,145),f'PARTE {part} DE 5 • {rng}',font=F(17,True),fill=WHITE,anchor='mm')
    top=190; footer=85; gap=16; n=len(days); ch=(H-top-footer-gap*(n-1))//n; yy=top
    for key in days:
        draw_card(im,d,key,22,yy,W-44,ch); yy+=ch+gap
    fy=H-68; d.line((42,fy,1358,fy),fill=GOLD,width=2)
    d.text((42,fy+12),'Fotos industriais são referências reais da região/setor e não representam fornecedor confirmado.',font=F(10),fill=MUTED)
    d.text((42,fy+30),'Salas VIP dependem de cartão/programa e regras vigentes. Guangzhou ↔ Yiwu permanece com modal a definir no V6 FINAL.',font=F(10),fill=MUTED)
    path=OUT/f'Missao_China_2026_FINAL_Parte_{part}.jpg'; im.save(path,'JPEG',quality=80,optimize=True,progressive=True); print(path)

for p,r,ds in PAGES: render(p,r,ds)
with open(OUT/'CREDITOS.txt','w',encoding='utf-8') as f:
    for k,(fn,cap,cr) in P.items(): f.write(f'{k}: {cap}\n{cr}\n{commons(fn)}\n\n')

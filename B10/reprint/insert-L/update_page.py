from pathlib import Path
src=(Path('../insert/page.html').read_text().replace('05S','05S2')
 .replace('Вкладыш с язычком','Г-образный вкладыш')
 .replace('1,81 г　/　11 мин 24 с','2,81 г　/　11 мин 30 с')
 .replace('<button data-mode="0" class="sel">На стойке</button><button data-mode="1">Вкладыш</button><button data-mode="2">Под клей</button>','<button data-mode="1" class="sel">Вкладыш</button><button data-mode="0">На стойке</button><button data-mode="2">Под клей</button>')
 .replace('Разрез сбоку','Посадка в разрезе'))
src=src[:src.index('<defs>')]+'''<defs>
<clipPath id="crop"><rect x="61" y="6" width="374" height="329" rx="8"/></clipPath></defs>
<g clip-path="url(#crop)">
 <g id="plane" stroke-linejoin="round" stroke-width=".08" fill-rule="evenodd">
 <path id="rail" stroke="#1b2c37" fill="#283f51"/>
 <path id="wall" stroke="#405966" fill="#6a8291"/>
 <path id="pin" stroke="#425968" fill="#b9c9d0"/>
 <path id="lower" stroke="#425968" fill="#b9c9d0"/>
 <path id="shoe" fill="#ed4932" stroke="#b92818"/>
 </g>
</g>
<g id="installed">
 <g stroke="#087467" stroke-width="1" fill="#087467">
 <path d="M37 84.55 H71 M37 267.25 H71 M44 84.55 V267.25" fill="none"/>
 <path d="M44 84.55 l-2.6 7 h5.2Z M44 267.25 l-2.6 -7 h5.2Z"/>
 </g>
 <text x="0" y="0" style="fill:#087467;font-size:14px" text-anchor="middle" transform="translate(32 176) rotate(-90)">42 мм</text>
 <text x="93" y="187" class="white" style="font-size:12px">Стойка</text>
 <path id="step" class="lead"/>
 <circle id="point" r="3.1" fill="#07685d" stroke="#fff"/>
 <text x="260" y="30" id="stepLabel">Ступенька стойки</text>
 <text x="260" y="47" class="dim" id="stepText">Ограничивает подъём</text>
 <path d="M184 79 L225 80 H252" class="lead"/><circle cx="184" cy="79" r="2.6" fill="white"/>
 <text x="260" y="83" class="red">Полка 5 мм</text>
 <text x="260" y="100" class="dim">Опора на стенку</text>
 <path d="M196 154 L231 147 H252" class="lead"/><circle cx="196" cy="154" r="2.7" fill="white"/>
 <text x="260" y="151">Верхний палец №09</text>
 <path d="M166 204 H252" stroke="white" stroke-width="2.5" fill="none"/>
 <path d="M166 204 H252" class="lead"/><circle cx="166" cy="204" r="2.7" fill="#fff"/>
 <text x="260" y="208" class="red">Вкладыш 3,10 мм</text>
 <path d="M207 243 L235 253 H252" class="lead"/><circle cx="207" cy="243" r="2.7" fill="#fff"/>
 <text x="260" y="257">Каретка</text>
 <path d="M178 293 L231 304 H252" class="lead"/><circle cx="178" cy="293" r="2.7" fill="white"/>
 <text x="260" y="308">Нижний палец №07</text>
</g>
<g id="motion">
 <text x="263" y="55" class="red" id="motionLine">Подведи сзади</text>
 <text x="263" y="74" class="dim" id="motionSub">Ниже ступеньки</text>
 <path d="M265 99 v98 m-5 -5 l5 5 l5 -5" fill="none" stroke="#086c60" stroke-width="1.6" id="direction"/>
</g>
</svg>
<div class="metrics"><div><strong>42 мм</strong><span>Глубина посадки</span></div><div><strong>3,10 мм</strong><span>Толщина</span></div><div><strong>14 мм</strong><span>Ширина</span></div></div>
</section></div>
<section class="footer">
<div class="item"><span class="num">1</span><div><b>Опусти каретку до 124 мм</b><p>Сними планшет. Подведи вкладыш сзади под ступеньку. Длинную стенку опусти в щель, короткая полка ляжет на край каретки.</p></div></div>
<div class="item"><span class="num">2</span><div><b>Проверь ход без клея</b><p>В зазоре 3,15 мм остаётся всего 0,05 мм. Если ход тугой, вынь вкладыш и понемногу шлифуй широкую плоскость со стороны стойки.</p></div></div>
<div class="item"><span class="num">3</span><div><b>Приклей полку к каретке</b><p>После подгонки нанеси немного клея снизу короткой полки. Оставь стойку и обе стороны длинной стенки чистыми.</p></div></div>
</section>
<p class="note"><b>Верхняя рабочая отметка — 172 мм.</b> В модели ступенька касается вкладыша на 173,2 мм. При сопротивлении остановись. Посадку и прочность нужно проверить на напечатанных деталях.</p>
</main><script>/*THREE*/</script><script>/*ORBIT*/</script><script>const data=/*PARTS*/{};</script><script>/*MAIN*/</script></body></html>
'''
Path('page.html').write_text(src)

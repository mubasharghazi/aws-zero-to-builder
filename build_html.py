import base64
import html
import os

def b64_img(path):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{data}"

# Reuse the exact 5x5 pixel mosaic colors from build_deck.py
MOSAIC_COLORS = [
    ["#FF6B1A", "#B2FF1A", "#26C6DA", "#B347FF", "#FF4D94"],
    ["#E65100", "#7ED321", "#0097A7", "#8B00D6", "#E60067"],
    ["#BF360C", "#4CAF50", "#006978", "#6A00A8", "#B80052"],
    ["#8D2800", "#2E7D32", "#004D57", "#4A0078", "#8A003D"],
    ["#5C1A00", "#1B5E20", "#00333B", "#310052", "#5C0029"],
]

def mosaic_svg(cell=10, gap=2):
    rects = []
    for r, row in enumerate(MOSAIC_COLORS):
        for c, col in enumerate(row):
            x = c * (cell + gap)
            y = r * (cell + gap)
            rects.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{col}"/>')
    sz = 5 * cell + 4 * gap
    return f'<svg width="{sz}" height="{sz}" viewBox="0 0 {sz} {sz}" xmlns="http://www.w3.org/2000/svg">{"".join(rects)}</svg>'

def smile_svg(w=190, h=28, sw=3.2):
    return (
        f'<svg class="aws-smile" width="{w}" height="{h}" viewBox="0 0 1000 320" '
        f'preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">'
        f'<path d="M 35 65 Q 500 370 930 115" fill="none" stroke="#FF9900" stroke-width="{sw*18}" stroke-linecap="round"/>'
        f'<path d="M 850 92 L 950 106 L 918 250" fill="none" stroke="#FF9900" stroke-width="{sw*18}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</svg>'
    )

def icon_svg(name, size=34):
    paths = {
        "book": '<rect x="2" y="3.5" width="10" height="17"/><rect x="12" y="3.5" width="10" height="17"/><line x1="5" y1="8.5" x2="9" y2="8.5"/><line x1="5" y1="12.5" x2="9" y2="12.5"/><line x1="15" y1="8.5" x2="19" y2="8.5"/><line x1="15" y1="12.5" x2="19" y2="12.5"/>',
        "terminal": '<rect x="1.5" y="3" width="21" height="18"/><line x1="1.5" y1="7.5" x2="22.5" y2="7.5"/><polyline points="6,11.5 9.5,14.5 6,17.5"/><line x1="12" y1="17.5" x2="17" y2="17.5"/>',
        "layers": '<rect x="3" y="3" width="13" height="13"/><rect x="8" y="8" width="13" height="13"/>',
        "badge": '<rect x="4" y="2.5" width="16" height="12.5"/><polyline points="8,15 6.5,22 12,18.8 17.5,22 16,15"/><polyline points="8.5,9 11,11.5 16,6.5"/>',
        "community": '<rect x="2.5" y="4" width="7.5" height="6.5"/><rect x="0.8" y="13" width="11" height="7"/><rect x="14" y="4" width="7.5" height="6.5"/><rect x="12.2" y="13" width="11" height="7"/>',
        "calendar": '<rect x="2.5" y="5" width="19" height="16"/><line x1="2.5" y1="9.8" x2="21.5" y2="9.8"/><line x1="7.5" y1="2.5" x2="7.5" y2="6.5"/><line x1="16.5" y1="2.5" x2="16.5" y2="6.5"/><line x1="6.8" y1="14.2" x2="10.2" y2="14.2"/><line x1="13.8" y1="14.2" x2="17.2" y2="14.2"/>',
        "play": '<rect x="2" y="3.5" width="20" height="17"/><polygon points="9.5,7.8 16.5,12 9.5,16.2"/>',
        "shield": '<polygon points="12,2 21,5.5 20,14.8 12,22 4,14.8 3,5.5"/><polyline points="8.2,11.8 11,14.6 16.5,8.8"/>',
        "wallet": '<rect x="2" y="5" width="20" height="14.5"/><rect x="14" y="10.2" width="8" height="5"/><line x1="5" y1="5" x2="17.5" y2="2"/>',
        "credit": '<rect x="1.5" y="4.8" width="21" height="14.4"/><line x1="1.5" y1="9.2" x2="22.5" y2="9.2"/><line x1="5" y1="14.5" x2="10.8" y2="14.5"/>',
        "alert": '<polygon points="12,2.5 22,20 2,20"/><line x1="12" y1="9" x2="12" y2="14"/><line x1="12" y1="16.5" x2="12" y2="17.6"/>',
        "monitor": '<rect x="2" y="3" width="20" height="13.8"/><line x1="12" y1="16.8" x2="12" y2="21"/><line x1="7" y1="21" x2="17" y2="21"/>',
        "globe": '<rect x="3" y="3" width="18" height="18"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="12" y1="3" x2="12" y2="21"/><line x1="3" y1="7.5" x2="21" y2="7.5"/><line x1="3" y1="16.5" x2="21" y2="16.5"/>',
        "search": '<rect x="3.5" y="3.5" width="12.5" height="12.5"/><line x1="16" y1="16" x2="21" y2="21"/>',
        "trash": '<line x1="4" y1="6" x2="20" y2="6"/><line x1="8.8" y1="3" x2="15.2" y2="3"/><rect x="5.5" y="6" width="13" height="15"/><line x1="9.8" y1="10" x2="9.8" y2="17.2"/><line x1="14.2" y1="10" x2="14.2" y2="17.2"/>',
        "lock": '<rect x="4.5" y="10.5" width="15" height="11"/><path d="M7.5 10.5 V5.5 H16.5 V10.5"/><line x1="12" y1="14.5" x2="12" y2="17.8"/>',
        "user": '<rect x="7.5" y="2.5" width="9" height="8.5"/><rect x="3.5" y="13.5" width="17" height="8"/>',
        "doc": '<rect x="4.5" y="2.5" width="15" height="19"/><line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="13.5" y2="16"/>',
        "mic": '<rect x="8.2" y="2.5" width="7.6" height="11"/><polyline points="5,10.5 5,15.5 19,15.5 19,10.5"/><line x1="12" y1="15.5" x2="12" y2="21"/><line x1="7.8" y1="21" x2="16.2" y2="21"/>',
    }
    return (
        f'<svg class="outline-icon" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="#F5F5F5" stroke-width="1.35" stroke-linecap="square" stroke-linejoin="miter">'
        f'{paths[name]}</svg>'
    )

def footer_html(num, total=10):
    return f'''
    <div class="slide-footer">
      <div class="footer-brand">
        {mosaic_svg(cell=4, gap=1)}
        <span class="mono">Builder Center</span>
      </div>
      <div class="footer-mid mono">AWS Zero to Builder &nbsp;|&nbsp; Mubashar Ghazi</div>
      <div class="footer-num mono">{num:02d} / {total:02d}</div>
    </div>'''

def header_html(kicker, heading, sublead, right_meta=""):
    return f'''
    <div class="slide-top">
      <span class="kicker">{kicker}</span>
      <span class="right-meta mono">{right_meta}</span>
    </div>
    <h1 class="slide-title">{heading}</h1>
    <p class="slide-sublead">{sublead}</p>
    <div class="hairline"></div>'''

NOTES = [
    """[SLIDE 1 — INTRO | ~30 seconds]

Kya bolna hai:
"Assalam-o-Alaikum everyone! Main Mubashar Ghazi hoon — Software Engineer, Cloud & AI field mein kaam karta hoon, AWS Certified hoon, aur Community Builder hoon. Is se pehle main AWS Student Builder Groups ka former Regional Captain reh chuka hoon, aur Pakistan mein OmniCrew tech community ka founder hoon. Pichlay saal AWS Community Day Lahore 2026 mein 'Building and Deploying AI-Powered Web Apps with AWS Amplify and Amazon Bedrock' par talk bhi di thi.

Aaj ka session bohot practical hai: short slides hain, aur taqreeban 20 minutes slides ke baad hum 30 minutes seedha LIVE DEMO dekhenge — Builder Center, Skill Builder, workshops, hackathons, AWS credits aur ek real AWS service! Aakhir mein 5 minutes Q&A hoga."

Demo cue: Abhi koi screen switch nahi karni. Students se chat mein puchhein: "Kitne logon ne pehle AWS use kiya hai? Zero ya thoda?"
Practical tip: "Aaj sirf notes na banayein — mere saath browser mein builder.aws.com khol kar rakhein taa ke session ke aakhir tak aapka pehla step ho chuka ho." """,

    """[SLIDE 2 — ROADMAP | ~2 minutes]

Kya bolna hai:
"Is poore session ka theme yeh 4 alfaz hain: Seekho. Practice. Build. Proof.
1. Learn — AWS Skill Builder se structured course lo.
2. Practice — real AWS environment mein hands-on labs aur workshops karo.
3. Build — credits aur Free Tier use karke chhote projects deploy karo.
4. Proof — Builder Center profile, articles, GitHub aur community mein apna kaam dikhao.

Aaj ki industry sirf PDF certificate dekh kar hire nahi karti — woh aapka banaya hua kaam dekhna chahti hai."

Practical tip: "Jab bhi koi naya cloud concept seekho, uske baad 1 chhota sa live project ya post zaroor banao — learning tabhi proof banti hai." """,

    """[SLIDE 3 — AWS BUILDER CENTER | ~3 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"AWS mein 3 alag cheezein hain:
• AWS Builder ID = aapka Student Card (sirf email se banta hai, koi credit card nahi chahiye).
• AWS Builder Center = aapka Campus (profile, badges, Spaces, articles, workshops aur hackathons).
• AWS Account = aapka Lab (jahan actual cloud services chalte hain aur billing hoti hai)."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. builder.aws.com open karein.
2. Apna Builder Center profile dikhayein — bio, links, aur badges.
3. 'Spaces' khol kar 1 active Space dikhayein.
4. Koi 1 useful community article khol kar scroll karein.

Practical tip: "Your profile is public proof, not just an account. Complete it properly — bio, real name, skills aur portfolio link daalein!" """,

    """[SLIDE 4 — AWS SKILL BUILDER | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"AWS Skill Builder official training platform hai:
1. Free self-paced courses aur learning paths.
2. Hands-on labs jo real AWS environment mein chalti hain.
3. Official certification exam preparation.
Free Builder ID se start karo; Premium mein full labs aur practice exams unlock hote hain."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. skillbuilder.aws open karein aur sign in dikhayein.
2. Beginner Learning Plan / path open karein.
3. 1 free course aur 1 Hands-on Lab page dikhayein.

Practical tip: "Do not collect 20 random courses. Finish one path, then build a project. Depth beats quantity in industry." """,

    """[SLIDE 5 — FREE FOR STUDENTS & HACKATHONS | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"Verified students ke liye reward ladder:
1. Verify student status →
2. 12 months Skill Builder Premium →
3. 7 badges = $10 credits →
4. 14 badges = +$20 credits →
5. 21 badges = exam voucher.
Yad rakhna: yeh badges Builder Center community activity se milte hain, sirf courses khatam karne se nahi."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. IMPORTANT (speaker only): Apna own Rewards page live mat kholna agar woh 'Unavailable' show kar raha ho.
2. Workshops page open karein.
3. builder.aws.com/build/hackathons open karein aur 1 hackathon mein deadline, team size aur eligibility rules dikhayein.

Practical tip: "Hackathons akele nahi, teams jeetti hain! OmniCrew x Olostep hackathon organize karte waqt yehi dekha ke jo teams rules dhyan se parh kar simple working demo banati hain, wohi jeetti hain." """,

    """[SLIDE 6 — AWS CREDITS, SAFELY | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"1. Naye AWS account par up to $200 tak credits mil sakte hain.
2. Yeh credits eligible AWS charges pay karte hain — cash nahi hain.
3. Kuch bhi build karne se PEHLE budget alert lagao.
Free Tier free plan 6 months ya credits khatam hone tak chalta hai. Redeem karne se pehle expiry date aur terms zaroor parh lein."

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. AWS Console → Billing and Cost Management → Credits (Billing → Credits → Redeem credit).
2. WARNING: Credit code, AWS Account ID ya email kabhi screen par show na hone dein!
3. AWS Budgets open karke alert create karna dikhayein.

Practical tip: "Getting credits is easy. Building a project without wasting them is the real skill." """,

    """[SLIDE 7 — YOUR FIRST AWS SERVICE | ~2 minutes slides + ~6 minutes LIVE DEMO]

Kya bolna hai:
"Har dafa bas yeh 4 simple steps follow karo:
1. AWS Console open karo (root account daily use ke liye nahi — IAM user use karo).
2. Top-right se Region select karo.
3. Search bar mein service dhoondo (Amazon S3 / AWS Lambda).
4. Kaam ke baad resources DELETE karo!"

Demo cue — AB LIVE DEMO PAR SWITCH KAREIN:
1. Region selector dikhayein, S3 ya Lambda search karein.
2. Ek chhota bucket/function live create karein aur phir usi waqt DELETE karein.

Practical tip: "A small live project is stronger than big empty claims — aur root account ko rozana use mat karna!" """,

    """[SLIDE 8 — INDUSTRY, BRANDING & COMMUNITY | ~3 minutes]

Kya bolna hai:
"Chain: Profile → Project → Article / Post → Community → Talk / Opportunity.
Meri story: community se seekha, projects aur learnings share kiye, OmniCrew start kiya, OmniCrew x Olostep hackathon organize kiya, AWS Student Builder Groups ka former Regional Captain raha (role ended December 2026), aur AWS Community Day Lahore 2026 mein talk di. Log unhi builders ko invite karte hain jinhein woh dekh sakte hain."

Practical tip: "No copy-paste motivational posts! Sirf real work, real learning, aur real mistakes share karo." """,

    """[SLIDE 9 — 7-DAY PLAN | ~2 minutes]

Kya bolna hai:
"Yeh raha aapka 7-day homework plan:
• Day 1: Builder ID + profile complete karo.
• Day 2: Student verification apply karo.
• Day 3: First Skill Builder course.
• Day 4: One hands-on lab.
• Day 5: One workshop.
• Day 6: AWS account + budget alert.
• Day 7: Small project + one post about it.
Saare official links screen par hain. Next slide par QR codes hain!"

Practical tip: "Aaj raat sone se pehle apna Builder ID zaroor bana lena. Aaj account banao, kal se builder bano!" """,

    """[SLIDE 10 — LET'S CONNECT & Q&A | ~5 minutes]

Kya bolna hai:
"Thank you so much for joining! Ab 5 minutes Q&A ke liye hain — jo bhi sawaal hai chat mein pooch lein ya mic open karein.
LinkedIn aur WhatsApp Channel ke QR codes scan karke connect karein — wahan regular cloud, AI aur student opportunities ke resources milte rahenge. Portfolio: mubasharghazi.me."

Demo cue: Q&A ke dauran yeh slide screen par hi rakhein taa ke har student QR codes scan kar sake.
Practical tip: "Jab apna pehla Builder Center profile ya project post karein, toh LinkedIn par mujhe tag zaroor karein!" """,
]

def build_html(out_path):
    speaker_img = b64_img("_speaker_cutout.png")
    qr_linkedin = b64_img("mubasharghazi-linkdein-qrcode.png")
    qr_whatsapp = b64_img("whatsapp-channel.png")

    slides_html = []

    # Slide 1 — Title
    slides_html.append(f'''
    <section class="slide active" data-index="0">
      <div class="s1-top">
        <div class="brand-lockup">
          {mosaic_svg(cell=7, gap=1.5)}
          <div class="brand-text mono">Builder<br>Center</div>
        </div>
        <div class="aws-top">
          <div class="aws-word">aws</div>
          {smile_svg(w=74, h=14, sw=3.2)}
        </div>
      </div>
      <div class="hairline"></div>
      <div class="s1-body">
        <div class="s1-left">
          <div class="tag-row">
            <span class="kicker">ONLINE SESSION</span>
            <span class="kicker-outline">STUDENTS</span>
          </div>
          <div class="s1-hero-aws">
            <span>AWS</span>
            {smile_svg(w=192, h=28, sw=3.0)}
          </div>
          <div class="s1-hero-title">Zero to Builder</div>
          <div class="s1-subtitle">Builder Center, Skill Builder, Credits, Labs &amp; Hackathons</div>
          <div class="s1-oneliner">A complete beginner roadmap to start AWS with free resources.</div>
        </div>
        <div class="s1-right">
          <div class="speaker-frame">
            <span class="speaker-label mono">SPEAKER</span>
            <img src="{speaker_img}" alt="Mubashar Ghazi"/>
            <div class="purple-bottom-bar"></div>
          </div>
        </div>
      </div>
      <div class="hairline"></div>
      <div class="s1-footer">
        <div>
          <div class="speaker-name">Mubashar Ghazi</div>
          <div class="speaker-line">Software Engineer | Cloud &amp; AI | AWS Certified | Community Builder</div>
        </div>
        <div class="footer-num mono">01 / 10</div>
      </div>
    </section>''')

    # Slide 2 — Roadmap
    slides_html.append(f'''
    <section class="slide" data-index="1">
      {header_html("ROADMAP", "Seekho. Practice. Build. Proof.", "Every part of this session maps to one of these four steps.", "04 STEPS")}
      <div class="content-area">
        <div class="row-4">
          <div class="card">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">01</span>{icon_svg("book")}</div>
            <div class="card-big">Learn</div>
            <div class="card-mono mono">Skill Builder</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Free courses and structured paths.</div>
          </div>
          <div class="arrow">→</div>
          <div class="card">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">02</span>{icon_svg("terminal")}</div>
            <div class="card-big">Practice</div>
            <div class="card-mono mono">Labs &amp; Workshops</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Hands-on in a real AWS environment.</div>
          </div>
          <div class="arrow">→</div>
          <div class="card">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">03</span>{icon_svg("layers")}</div>
            <div class="card-big">Build</div>
            <div class="card-mono mono">AWS Services</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Small working apps on cloud credits.</div>
          </div>
          <div class="arrow">→</div>
          <div class="card highlight">
            <div class="card-bar purple"></div>
            <div class="card-head"><span class="mono">04</span>{icon_svg("badge")}</div>
            <div class="card-big">Proof</div>
            <div class="card-mono mono">Profile &amp; Community</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Public profile, posts, projects and talks.</div>
          </div>
        </div>
        <div class="callout-bar">
          A certificate alone is not enough. Industry wants proof that you built something.
        </div>
        <div class="hashtags mono"># roadmap &nbsp; # learn-by-building &nbsp; # proof-of-work</div>
      </div>
      {footer_html(2)}
    </section>''')

    # Slide 3 — AWS Builder Center
    slides_html.append(f'''
    <section class="slide" data-index="2">
      {header_html("BUILDER CENTER", "AWS Builder Center", "Your free home for an AWS profile, community learning, workshops, and events.", "builder.aws.com")}
      <div class="content-area">
        <div class="list-rows">
          <div class="list-row">
            {icon_svg("badge")}
            <div>
              <div class="row-title">Your public builder profile and badges</div>
              <div class="row-sub">Show verified learning and activity with one shareable link.</div>
            </div>
          </div>
          <div class="list-row">
            {icon_svg("community")}
            <div>
              <div class="row-title">Articles, Spaces and community learning</div>
              <div class="row-sub">Read real tutorials, join topic Spaces, and follow builders.</div>
            </div>
          </div>
          <div class="list-row last">
            {icon_svg("calendar")}
            <div>
              <div class="row-title">Workshops, hackathons and Student Rewards</div>
              <div class="row-sub">Free events, team challenges, and student-only perks.</div>
            </div>
          </div>
        </div>
        <div class="micro-label mono">HOW THE THREE ACCOUNTS WORK TOGETHER</div>
        <div class="row-3-tight">
          <div class="mini-box">
            <div class="card-bar"></div>
            <div class="mini-title">Builder ID</div>
            <div class="mini-mono mono">= Student card</div>
            <div class="mini-desc">One free login for learning and community platforms.</div>
          </div>
          <div class="arrow">→</div>
          <div class="mini-box highlight">
            <div class="card-bar purple"></div>
            <div class="mini-title">Builder Center</div>
            <div class="mini-mono mono">= Campus</div>
            <div class="mini-desc">Profile, Spaces, articles, workshops and hackathons.</div>
          </div>
          <div class="arrow">→</div>
          <div class="mini-box">
            <div class="card-bar"></div>
            <div class="mini-title">AWS Account</div>
            <div class="mini-mono mono">= Lab</div>
            <div class="mini-desc">Console where you run real cloud services.</div>
          </div>
        </div>
        <div class="hashtags mono"># builder-center &nbsp; # community &nbsp; # badges</div>
      </div>
      {footer_html(3)}
    </section>''')

    # Slide 4 — AWS Skill Builder
    slides_html.append(f'''
    <section class="slide" data-index="3">
      {header_html("SKILL BUILDER", "AWS Skill Builder", "Official AWS platform to learn cloud step by step and prepare for certifications.", "skillbuilder.aws")}
      <div class="content-area">
        <div class="row-3">
          <div class="card tall">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">01</span>{icon_svg("play")}</div>
            <div class="card-mid">Free self-paced courses and learning paths</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Follow guided tracks from cloud basics to AI and developer roles.</div>
          </div>
          <div class="card tall">
            <div class="card-bar purple"></div>
            <div class="card-head"><span class="mono muted">02</span>{icon_svg("terminal")}</div>
            <div class="card-mid">Hands-on labs in a real AWS environment</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Practice inside temporary sandbox accounts safely.</div>
          </div>
          <div class="card tall">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">03</span>{icon_svg("shield")}</div>
            <div class="card-mid">Certification exam preparation</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Official domains, practice questions, and exam readiness steps.</div>
          </div>
        </div>
        <div class="compare-box">
          <div class="compare-top">
            <div class="compare-item">
              <span class="kicker-outline sm">FREE</span>
              <span>Start with Builder ID — no card needed</span>
            </div>
            <div class="v-divider"></div>
            <div class="compare-item">
              <span class="kicker sm">PREMIUM</span>
              <span>Full hands-on labs &amp; official practice exams</span>
            </div>
          </div>
          <div class="hairline-sm"></div>
          <div class="compare-main">Free account to start. Premium unlocks full labs and practice exams.</div>
        </div>
        <div class="hashtags mono"># skill-builder &nbsp; # free-courses &nbsp; # hands-on-labs</div>
      </div>
      {footer_html(4)}
    </section>''')

    # Slide 5 — Free for students
    slides_html.append(f'''
    <section class="slide" data-index="4">
      {header_html("STUDENT REWARDS", "Free for students", "Verified students can unlock Skill Builder Premium, credits, and an exam voucher.", "REWARD LADDER")}
      <div class="content-area">
        <div class="ladder">
          <div class="step-card h1">
            <div class="card-bar"></div>
            <div class="step-lbl mono">STEP 01</div>
            <div class="step-main">Verify student status</div>
            <div class="hairline-sm"></div>
            <div class="step-sub">Confirm via your student email</div>
          </div>
          <div class="arrow low">→</div>
          <div class="step-card h2">
            <div class="card-bar"></div>
            <div class="step-lbl mono">STEP 02</div>
            <div class="step-main">12 months Skill Builder Premium</div>
            <div class="hairline-sm"></div>
            <div class="step-sub">Full labs &amp; exam prep unlocked</div>
          </div>
          <div class="arrow low">→</div>
          <div class="step-card h3">
            <div class="card-bar"></div>
            <div class="step-lbl mono">STEP 03</div>
            <div class="step-main">7 badges = $10 credits</div>
            <div class="hairline-sm"></div>
            <div class="step-sub">First milestone for building</div>
          </div>
          <div class="arrow low">→</div>
          <div class="step-card h4">
            <div class="card-bar"></div>
            <div class="step-lbl mono">STEP 04</div>
            <div class="step-main">14 badges = +$20 credits</div>
            <div class="hairline-sm"></div>
            <div class="step-sub">Build larger cloud demos</div>
          </div>
          <div class="arrow low">→</div>
          <div class="step-card h5 highlight">
            <div class="card-bar purple"></div>
            <div><span class="kicker sm">STEP 05</span></div>
            <div class="step-main">21 badges = exam voucher</div>
            <div class="hairline-sm"></div>
            <div class="step-sub">Move toward certification</div>
          </div>
        </div>
        <div class="callout-bar stacked">
          <div>Badges come from Builder Center community activity, not only course completion.</div>
          <span class="mono callout-sub">WORKSHOPS &nbsp;·&nbsp; ARTICLES &nbsp;·&nbsp; HACKATHONS &nbsp;·&nbsp; COMMUNITY PARTICIPATION</span>
        </div>
        <div class="hashtags mono"># student-rewards &nbsp; # hackathons &nbsp; # workshops</div>
      </div>
      {footer_html(5)}
    </section>''')

    # Slide 6 — AWS credits, safely
    slides_html.append(f'''
    <section class="slide" data-index="5">
      {header_html("CREDITS &amp; BILLING", "AWS credits, safely", "Credits let you learn on real infrastructure — protect them with budgets first.", "aws.amazon.com/free")}
      <div class="content-area">
        <div class="list-rows">
          <div class="list-row">
            {icon_svg("wallet")}
            <div>
              <div class="row-title">New AWS account: up to $200 in credits</div>
              <div class="row-sub">Explore eligible services under the free plan before spending anything.</div>
            </div>
          </div>
          <div class="list-row">
            {icon_svg("credit")}
            <div>
              <div class="row-title">Credits pay eligible AWS charges. They are not cash.</div>
              <div class="row-sub">Always check expiry dates and service terms before redeeming.</div>
            </div>
          </div>
          <div class="list-row last">
            {icon_svg("alert")}
            <div>
              <div class="row-title">Set a budget alert before you build anything.</div>
              <div class="row-sub">Get email warnings immediately if usage approaches your limit.</div>
            </div>
          </div>
        </div>
        <div class="micro-label mono">HOW TO REDEEM A CREDIT CODE</div>
        <div class="flow-row">
          <div class="flow-box"><div class="card-bar"></div>Billing</div>
          <div class="arrow">→</div>
          <div class="flow-box"><div class="card-bar"></div>Credits</div>
          <div class="arrow">→</div>
          <div class="flow-box highlight"><div class="card-bar purple"></div>Redeem credit</div>
          <div class="safety-note">
            <div class="mono muted sm-lbl">BEFORE REDEEMING</div>
            <div>Check expiry date &amp; eligible services in Billing Console.</div>
          </div>
        </div>
        <div class="hashtags mono"># aws-credits &nbsp; # billing-safety &nbsp; # budgets</div>
      </div>
      {footer_html(6)}
    </section>''')

    # Slide 7 — Your first AWS service
    slides_html.append(f'''
    <section class="slide" data-index="6">
      {header_html("AWS CONSOLE", "Your first AWS service", "Follow these four steps every time you test or build in the AWS Console.", "04 STEPS")}
      <div class="content-area">
        <div class="row-4">
          <div class="card">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">01</span>{icon_svg("monitor")}</div>
            <div class="card-mid">1. Open AWS Console</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Sign in using your daily IAM user.</div>
          </div>
          <div class="arrow">→</div>
          <div class="card">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">02</span>{icon_svg("globe")}</div>
            <div class="card-mid">2. Select your region</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Keep all resources in the same region.</div>
          </div>
          <div class="arrow">→</div>
          <div class="card">
            <div class="card-bar"></div>
            <div class="card-head"><span class="mono muted">03</span>{icon_svg("search")}</div>
            <div class="card-mid">3. Search the service</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Try Amazon S3 or AWS Lambda first.</div>
          </div>
          <div class="arrow">→</div>
          <div class="card highlight">
            <div class="card-bar purple"></div>
            <div class="card-head"><span class="mono">04</span>{icon_svg("trash")}</div>
            <div class="card-mid">4. Delete resources after use</div>
            <div class="hairline-sm"></div>
            <div class="card-desc">Clean up so nothing keeps running.</div>
          </div>
        </div>
        <div class="callout-bar icon-callout">
          {icon_svg("lock", 30)}
          <span class="kicker-outline sm">SECURITY</span>
          <span>Turn on MFA. Never upload access keys to GitHub.</span>
        </div>
        <div class="hashtags mono"># aws-console &nbsp; # iam-security &nbsp; # first-deploy</div>
      </div>
      {footer_html(7)}
    </section>''')

    # Slide 8 — Industry, branding and community
    slides_html.append(f'''
    <section class="slide" data-index="7">
      {header_html("INDUSTRY &amp; BRAND", "Proof creates opportunities", "Turn what you learn into visible work that mentors and recruiters can find.", "COMMUNITY")}
      <div class="content-area">
        <div class="chain-row">
          <div class="chain-box"><div class="card-bar"></div>{icon_svg("user")}<div>Profile</div></div>
          <div class="arrow">→</div>
          <div class="chain-box"><div class="card-bar"></div>{icon_svg("layers")}<div>Project</div></div>
          <div class="arrow">→</div>
          <div class="chain-box"><div class="card-bar"></div>{icon_svg("doc")}<div>Article / Post</div></div>
          <div class="arrow">→</div>
          <div class="chain-box"><div class="card-bar"></div>{icon_svg("community")}<div>Community</div></div>
          <div class="arrow">→</div>
          <div class="chain-box highlight"><div class="card-bar purple"></div>{icon_svg("mic")}<div>Talk /<br>Opportunity</div></div>
        </div>
        <div class="hairline"></div>
        <div class="numbered-lines">
          <div class="n-line"><span class="tick"></span><span class="mono num">01</span><span>Build in public, with real work.</span></div>
          <div class="n-line"><span class="tick"></span><span class="mono num">02</span><span>One useful post or article every week.</span></div>
          <div class="n-line"><span class="tick"></span><span class="mono num">03</span><span>Community is where mentors, teams and invitations come from.</span></div>
        </div>
        <div class="proof-strip mono">
          AWS Community Day Lahore 2026 Speaker &nbsp;·&nbsp; Founder, OmniCrew &nbsp;·&nbsp; Former Regional Captain, AWS Student Builder Groups
        </div>
        <div class="hashtags mono"># build-in-public &nbsp; # branding &nbsp; # community</div>
      </div>
      {footer_html(8)}
    </section>''')

    # Slide 9 — Your 7-day plan (NO date / NO coming soon!)
    slides_html.append(f'''
    <section class="slide" data-index="8">
      {header_html("7-DAY PLAN", "Start this week", "One small step a day turns zero experience into real proof.", "ACTION PLAN")}
      <div class="content-area">
        <div class="plan-grid">
          <div class="plan-col">
            <div class="plan-row"><span class="tick"></span><span class="mono day hi">DAY 01</span><span class="task hi">Builder ID + complete profile</span></div>
            <div class="plan-row"><span class="mono day">DAY 02</span><span class="task">Student verification</span></div>
            <div class="plan-row"><span class="mono day">DAY 03</span><span class="task">First Skill Builder course</span></div>
            <div class="plan-row last"><span class="mono day">DAY 04</span><span class="task">One hands-on lab</span></div>
          </div>
          <div class="plan-col">
            <div class="plan-row"><span class="mono day">DAY 05</span><span class="task">One workshop</span></div>
            <div class="plan-row"><span class="mono day">DAY 06</span><span class="task">AWS account + budget alert</span></div>
            <div class="plan-row"><span class="tick"></span><span class="mono day hi">DAY 07</span><span class="task hi">Small project + one post about it</span></div>
            <div class="plan-row last"><span class="kicker-outline sm">HOMEWORK</span><span class="task muted">Create your Builder ID today</span></div>
          </div>
        </div>
        <div class="hairline"></div>
        <div class="links-block">
          <div class="mono muted sm-lbl">OFFICIAL LINKS</div>
          <div class="mono links-row">
            <a href="https://builder.aws.com" target="_blank" rel="noopener">builder.aws.com</a> &nbsp;·&nbsp;
            <a href="https://skillbuilder.aws" target="_blank" rel="noopener">skillbuilder.aws</a> &nbsp;·&nbsp;
            <a href="https://aws.amazon.com/free" target="_blank" rel="noopener">aws.amazon.com/free</a> &nbsp;·&nbsp;
            <a href="https://builder.aws.com/build/hackathons" target="_blank" rel="noopener">builder.aws.com/build/hackathons</a> &nbsp;·&nbsp;
            <a href="https://mubasharghazi.me" target="_blank" rel="noopener">mubasharghazi.me</a>
          </div>
        </div>
        <div class="navy-banner">
          <div class="navy-text">Aaj account banao, kal se builder bano.</div>
          <a class="navy-btn" href="https://builder.aws.com" target="_blank" rel="noopener">START BUILDING</a>
        </div>
      </div>
      {footer_html(9)}
    </section>''')

    # Slide 10 — Let's connect (BIG QR codes)
    slides_html.append(f'''
    <section class="slide" data-index="9">
      {header_html("Q&amp;A &amp; CONNECT", "Let's connect", "Scan to follow updates, resources, and future community sessions.", "THANK YOU")}
      <div class="content-area connect-area">
        <div class="connect-left">
          <div class="qa-card">
            <div class="card-bar purple"></div>
            <span class="kicker-outline sm">Q &amp; A</span>
            <div class="qa-title">Questions?</div>
            <div class="qa-desc">Ask anything about Builder Center, Skill Builder, labs, credits, or hackathons.</div>
            <div class="hairline-sm"></div>
            <a class="mono qa-link" href="https://mubasharghazi.me" target="_blank" rel="noopener">mubasharghazi.me</a>
          </div>
          <div class="connect-speaker">
            <div class="speaker-name">Mubashar Ghazi</div>
            <div class="speaker-line">Software Engineer | Cloud &amp; AI<br>AWS Certified | Community Builder</div>
          </div>
        </div>
        <div class="connect-qrs">
          <div class="qr-card">
            <div class="card-bar purple"></div>
            <div class="qr-white">
              <img src="{qr_linkedin}" alt="LinkedIn QR Code"/>
            </div>
            <div class="qr-title mono">LINKEDIN</div>
            <div class="qr-sub">Connect &amp; follow posts</div>
          </div>
          <div class="qr-card">
            <div class="card-bar"></div>
            <div class="qr-white">
              <img src="{qr_whatsapp}" alt="WhatsApp Channel QR Code"/>
            </div>
            <div class="qr-title mono">WHATSAPP CHANNEL</div>
            <div class="qr-sub">Resources &amp; updates</div>
          </div>
        </div>
      </div>
      {footer_html(10)}
    </section>''')

    notes_json = "[" + ",".join(
        '"' + n.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
        for n in NOTES
    ) + "]"

    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>AWS Zero to Builder — Mubashar Ghazi</title>
<style>
  * {{
    box-sizing: border-box;
    border-radius: 0 !important;
    box-shadow: none !important;
  }}
  :root {{
    --bg: #0A0A0A;
    --surface: #111111;
    --surface-alt: #151515;
    --hairline: #2A2A2A;
    --border-mid: #3D3D3D;
    --border-light: #666666;
    --white: #F5F5F5;
    --light: #D2D2D2;
    --gray: #A6A6A6;
    --muted: #888888;
    --dim: #686868;
    --purple: #8B00D6;
    --navy: #001A66;
    --orange: #FF9900;
    --sans: "Segoe UI", "Amazon Ember", system-ui, -apple-system, sans-serif;
    --mono: "Consolas", "Cascadia Mono", ui-monospace, monospace;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    background: #000000;
    color: var(--white);
    font-family: var(--sans);
    overflow: hidden;
  }}
  .stage {{
    position: fixed;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .deck-scaler {{
    width: 1280px;
    height: 720px;
    position: relative;
    transform-origin: center center;
  }}
  .slide {{
    position: absolute;
    inset: 0;
    width: 1280px;
    height: 720px;
    background-color: var(--bg);
    background-image:
      linear-gradient(to right, #131313 1px, transparent 1px),
      linear-gradient(to bottom, #131313 1px, transparent 1px);
    background-size: 52px 52px;
    padding: 40px 72px 26px 72px;
    display: none;
    flex-direction: column;
    overflow: hidden;
    border: 1px solid #1C1C1C;
  }}
  .slide.active {{
    display: flex;
  }}
  .mono {{ font-family: var(--mono); }}
  .muted {{ color: var(--muted); }}
  .hairline {{ height: 1px; background: var(--hairline); width: 100%; flex-shrink: 0; }}
  .hairline-sm {{ height: 1px; background: var(--hairline); width: 100%; margin: 12px 0; }}
  .v-divider {{ width: 1px; height: 22px; background: var(--hairline); }}

  /* Kicker tags (sharp rectangular) */
  .kicker {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--purple);
    color: var(--white);
    font-family: var(--mono);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    padding: 6px 14px;
    text-transform: uppercase;
  }}
  .kicker.sm {{ font-size: 10.5px; padding: 4px 10px; }}
  .kicker-outline {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border: 1px solid var(--border-light);
    color: var(--light);
    font-family: var(--mono);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    padding: 5px 14px;
    text-transform: uppercase;
  }}
  .kicker-outline.sm {{ font-size: 10.5px; padding: 3px 10px; }}

  /* Header & Footer */
  .slide-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
  }}
  .right-meta {{ font-size: 11.5px; color: var(--dim); letter-spacing: 0.06em; }}
  .slide-title {{
    margin: 0 0 8px 0;
    font-size: 46px;
    font-weight: 700;
    line-height: 1.05;
    color: var(--white);
    letter-spacing: -0.01em;
  }}
  .slide-sublead {{
    margin: 0 0 16px 0;
    font-size: 17px;
    color: var(--gray);
  }}
  .content-area {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 24px 0 18px 0;
  }}
  .slide-footer {{
    border-top: 1px solid var(--hairline);
    padding-top: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;
  }}
  .footer-brand {{
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 12.5px;
    color: var(--white);
  }}
  .footer-mid {{ font-size: 11px; color: var(--dim); }}
  .footer-num {{ font-size: 13px; color: var(--light); letter-spacing: 0.04em; }}

  /* Slide 1 */
  .s1-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
  }}
  .brand-lockup {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .brand-text {{ font-size: 16px; line-height: 1.08; color: var(--white); }}
  .aws-top {{ display: flex; flex-direction: column; align-items: center; }}
  .aws-word {{ font-size: 30px; font-weight: 700; line-height: 0.92; color: var(--white); letter-spacing: -0.02em; }}
  .s1-body {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 44px;
    padding: 18px 0;
  }}
  .s1-left {{ flex: 1; }}
  .tag-row {{ display: flex; gap: 12px; margin-bottom: 26px; }}
  .s1-hero-aws {{
    display: inline-flex;
    flex-direction: column;
    font-size: 86px;
    font-weight: 700;
    line-height: 0.88;
    color: var(--white);
    margin-bottom: 10px;
  }}
  .s1-hero-aws .aws-smile {{ margin-top: 2px; margin-left: 2px; }}
  .s1-hero-title {{
    font-size: 76px;
    font-weight: 700;
    line-height: 1.02;
    color: var(--white);
    margin-bottom: 22px;
    letter-spacing: -0.015em;
  }}
  .s1-subtitle {{ font-size: 24px; color: var(--light); margin-bottom: 12px; }}
  .s1-oneliner {{ font-size: 17.5px; color: var(--gray); }}
  .speaker-frame {{
    position: relative;
    width: 342px;
    height: 368px;
    background: var(--surface);
    border: 1px solid var(--hairline);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    overflow: hidden;
  }}
  .speaker-label {{
    position: absolute;
    top: 14px;
    left: 16px;
    font-size: 11px;
    color: var(--muted);
    letter-spacing: 0.08em;
    z-index: 2;
  }}
  .speaker-frame img {{
    width: 332px;
    height: 332px;
    object-fit: contain;
    display: block;
    margin-bottom: 6px;
  }}
  .purple-bottom-bar {{
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 6px;
    background: var(--purple);
  }}
  .s1-footer {{
    padding-top: 18px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
  }}
  .speaker-name {{ font-size: 23px; font-weight: 700; color: var(--white); margin-bottom: 4px; }}
  .speaker-line {{ font-size: 15px; color: var(--gray); }}

  /* Cards & Grids */
  .row-4, .row-3, .row-3-tight, .flow-row, .chain-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  .arrow {{
    font-family: var(--mono);
    font-size: 22px;
    color: var(--gray);
    flex-shrink: 0;
  }}
  .arrow.low {{ align-self: flex-end; margin-bottom: 72px; }}
  .card {{
    position: relative;
    flex: 1;
    background: var(--surface);
    border: 1px solid var(--hairline);
    padding: 24px 22px;
    min-height: 256px;
    display: flex;
    flex-direction: column;
  }}
  .card.tall {{ min-height: 244px; }}
  .card.highlight {{ border-color: var(--purple); background: var(--surface-alt); }}
  .card-bar {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 5px;
    background: var(--border-mid);
  }}
  .card-bar.purple {{ background: var(--purple); }}
  .card-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
    font-size: 13px;
  }}
  .card-big {{ font-size: 31px; font-weight: 700; margin-bottom: 8px; }}
  .card-mid {{ font-size: 23px; font-weight: 700; line-height: 1.22; margin-bottom: 6px; min-height: 60px; }}
  .card-mono {{ font-size: 12.5px; color: var(--gray); }}
  .card-desc {{ font-size: 15.5px; color: var(--gray); line-height: 1.35; }}

  .callout-bar {{
    background: var(--surface);
    border: 1px solid var(--hairline);
    border-left: 7px solid var(--purple);
    padding: 20px 26px;
    font-size: 23px;
    font-weight: 700;
    color: var(--white);
  }}
  .callout-bar.stacked {{
    display: flex;
    flex-direction: column;
    gap: 8px;
    font-size: 21px;
  }}
  .callout-sub {{ font-size: 11.5px; color: var(--gray); font-weight: 400; letter-spacing: 0.05em; }}
  .callout-bar.icon-callout {{
    display: flex;
    align-items: center;
    gap: 16px;
    font-size: 23.5px;
  }}
  .hashtags {{ font-size: 12.5px; color: var(--muted); letter-spacing: 0.02em; }}

  /* List rows (Slides 3 & 6) */
  .list-rows {{ display: flex; flex-direction: column; }}
  .list-row {{
    display: flex;
    align-items: center;
    gap: 20px;
    padding: 13px 0;
    border-bottom: 1px solid var(--hairline);
  }}
  .list-row.last {{ border-bottom: none; }}
  .row-title {{ font-size: 24px; font-weight: 700; color: var(--white); margin-bottom: 3px; }}
  .row-sub {{ font-size: 15.5px; color: var(--gray); }}
  .micro-label {{ font-size: 11.5px; color: var(--muted); letter-spacing: 0.07em; margin-top: 6px; }}
  .mini-box {{
    position: relative;
    flex: 1;
    background: var(--surface);
    border: 1px solid var(--border-mid);
    padding: 18px 20px;
  }}
  .mini-box.highlight {{ border-color: var(--purple); background: var(--surface-alt); }}
  .mini-title {{ font-size: 22px; font-weight: 700; margin-bottom: 3px; }}
  .mini-mono {{ font-size: 13px; font-weight: 700; color: var(--light); margin-bottom: 8px; }}
  .mini-desc {{ font-size: 14px; color: var(--gray); line-height: 1.3; }}

  /* Compare box (Slide 4) */
  .compare-box {{
    background: var(--surface);
    border: 1px solid var(--border-mid);
    border-left: 7px solid var(--purple);
    padding: 16px 24px;
  }}
  .compare-top {{ display: flex; align-items: center; gap: 22px; }}
  .compare-item {{ display: flex; align-items: center; gap: 12px; font-size: 15px; color: var(--gray); }}
  .compare-main {{ font-size: 20px; font-weight: 700; color: var(--white); }}

  /* Reward ladder (Slide 5) */
  .ladder {{
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 10px;
    height: 292px;
  }}
  .step-card {{
    position: relative;
    flex: 1;
    background: var(--surface);
    border: 1px solid var(--border-mid);
    padding: 18px 16px 16px 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .step-card.highlight {{ border-color: var(--purple); background: var(--surface-alt); }}
  .step-card.h1 {{ height: 196px; }}
  .step-card.h2 {{ height: 220px; }}
  .step-card.h3 {{ height: 244px; }}
  .step-card.h4 {{ height: 268px; }}
  .step-card.h5 {{ height: 292px; }}
  .step-lbl {{ font-size: 11.5px; color: var(--muted); font-weight: 700; }}
  .step-main {{ font-size: 18px; font-weight: 700; line-height: 1.22; color: var(--white); margin-top: 8px; flex: 1; }}
  .step-sub {{ font-size: 13.5px; color: var(--gray); line-height: 1.25; }}

  /* Flow (Slide 6) */
  .flow-box {{
    position: relative;
    width: 215px;
    height: 88px;
    background: var(--surface);
    border: 1px solid var(--border-mid);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    font-weight: 700;
  }}
  .flow-box.highlight {{ border-color: var(--purple); background: var(--surface-alt); }}
  .safety-note {{
    flex: 1;
    margin-left: 14px;
    height: 88px;
    background: var(--surface);
    border: 1px solid var(--hairline);
    border-left: 6px solid var(--border-light);
    padding: 14px 18px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 5px;
    font-size: 14.5px;
    color: var(--light);
  }}
  .sm-lbl {{ font-size: 11px; letter-spacing: 0.06em; }}

  /* Chain (Slide 8) */
  .chain-box {{
    position: relative;
    flex: 1;
    height: 142px;
    background: var(--surface);
    border: 1px solid var(--border-mid);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 12px;
    font-size: 18px;
    font-weight: 700;
    text-align: center;
    line-height: 1.18;
  }}
  .chain-box.highlight {{ border-color: var(--purple); background: var(--surface-alt); }}
  .numbered-lines {{ display: flex; flex-direction: column; gap: 14px; }}
  .n-line {{
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 24px;
    font-weight: 700;
  }}
  .tick {{
    display: inline-block;
    width: 7px;
    height: 18px;
    background: var(--purple);
    flex-shrink: 0;
  }}
  .n-line .num {{ font-size: 13.5px; color: var(--light); width: 28px; }}
  .proof-strip {{
    background: var(--surface);
    border: 1px solid var(--hairline);
    border-left: 6px solid var(--purple);
    padding: 11px 18px;
    font-size: 11.8px;
    color: var(--light);
  }}

  /* Slide 9 — 7-day plan & Navy Banner */
  .plan-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 52px;
  }}
  .plan-col {{ display: flex; flex-direction: column; }}
  .plan-row {{
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px 0;
    border-bottom: 1px solid var(--hairline);
  }}
  .plan-row.last {{ border-bottom: none; }}
  .day {{ font-size: 12.5px; font-weight: 700; color: var(--muted); width: 64px; flex-shrink: 0; }}
  .day.hi {{ color: var(--white); }}
  .task {{ font-size: 19px; color: var(--white); }}
  .task.hi {{ font-weight: 700; }}
  .task.muted {{ color: var(--gray); font-size: 17px; }}
  .links-block {{ display: flex; flex-direction: column; gap: 6px; }}
  .links-row {{ font-size: 14px; color: var(--light); }}
  .links-row a, .qa-link {{
    color: var(--light);
    text-decoration: none;
    border-bottom: 1px solid var(--border-mid);
  }}
  .links-row a:hover, .qa-link:hover {{ color: var(--white); border-bottom-color: var(--purple); }}
  .navy-banner {{
    background: var(--navy);
    padding: 24px 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .navy-text {{ font-size: 27px; font-weight: 700; color: var(--white); }}
  .navy-btn {{
    background: #FFFFFF;
    color: #0A0A0A;
    font-family: var(--sans);
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.06em;
    padding: 14px 32px;
    text-decoration: none;
    display: inline-block;
  }}

  /* Slide 10 — Let's connect (BIG QR codes) */
  .connect-area {{
    flex-direction: row !important;
    align-items: center;
    justify-content: space-between;
    gap: 44px;
  }}
  .connect-left {{
    width: 470px;
    display: flex;
    flex-direction: column;
    gap: 28px;
  }}
  .qa-card {{
    position: relative;
    background: var(--surface);
    border: 1px solid var(--hairline);
    padding: 30px 28px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
  }}
  .qa-title {{ font-size: 38px; font-weight: 700; margin: 16px 0 8px 0; }}
  .qa-desc {{ font-size: 16px; color: var(--gray); line-height: 1.4; }}
  .qa-link {{ font-size: 16px; font-weight: 700; }}
  .connect-speaker {{ display: flex; flex-direction: column; gap: 4px; }}
  .connect-qrs {{
    flex: 1;
    display: flex;
    justify-content: flex-end;
    gap: 36px;
  }}
  .qr-card {{
    position: relative;
    width: 298px;
    background: var(--surface);
    border: 1px solid var(--border-mid);
    padding: 26px 22px 22px 22px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .qr-white {{
    width: 252px;
    height: 252px;
    background: #FFFFFF;
    padding: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 16px;
  }}
  .qr-white img {{ width: 100%; height: 100%; display: block; }}
  .qr-title {{ font-size: 14px; font-weight: 700; color: var(--white); letter-spacing: 0.06em; margin-bottom: 4px; }}
  .qr-sub {{ font-size: 13.5px; color: var(--gray); }}

  /* Floating minimalist presenter controls (hidden when printing) */
  .controls {{
    position: fixed;
    bottom: 14px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(10, 10, 10, 0.92);
    border: 1px solid var(--hairline);
    padding: 6px 10px;
    font-family: var(--mono);
    font-size: 11px;
    opacity: 0.18;
    transition: opacity 0.18s ease;
    z-index: 50;
  }}
  .controls:hover {{ opacity: 1; }}
  .controls button {{
    background: transparent;
    border: 1px solid var(--border-mid);
    color: var(--light);
    font-family: var(--mono);
    font-size: 11px;
    padding: 4px 10px;
    cursor: pointer;
  }}
  .controls button:hover {{ background: var(--purple); border-color: var(--purple); color: var(--white); }}
  .controls .c-count {{ color: var(--light); padding: 0 8px; }}

  /* Speaker notes drawer (press N) */
  .notes-drawer {{
    position: fixed;
    right: 0;
    top: 0;
    bottom: 0;
    width: 420px;
    max-width: 92vw;
    background: #0D0D0D;
    border-left: 1px solid var(--purple);
    padding: 22px;
    display: none;
    flex-direction: column;
    z-index: 60;
    overflow-y: auto;
  }}
  .notes-drawer.open {{ display: flex; }}
  .notes-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--hairline);
  }}
  .notes-body {{
    font-size: 14px;
    line-height: 1.6;
    color: var(--light);
    white-space: pre-wrap;
    font-family: var(--sans);
  }}

  /* Print to 16:9 PDF */
  @page {{ size: 1280px 720px; margin: 0; }}
  @media print {{
    html, body {{ width: 1280px; height: auto; overflow: visible; background: #0A0A0A; }}
    .stage {{ position: static; display: block; }}
    .deck-scaler {{ transform: none !important; width: 1280px; height: auto; }}
    .slide {{
      position: relative;
      display: flex !important;
      page-break-after: always;
      break-after: page;
      border: none;
    }}
    .controls, .notes-drawer {{ display: none !important; }}
  }}
</style>
</head>
<body>
  <div class="stage">
    <div class="deck-scaler" id="deckScaler">
      {"".join(slides_html)}
    </div>
  </div>

  <div class="controls" id="controls">
    <button onclick="prev()">PREV</button>
    <span class="c-count" id="cCount">01 / 10</span>
    <button onclick="next()">NEXT</button>
    <button onclick="toggleNotes()">NOTES [N]</button>
    <button onclick="toggleFS()">FULL [F]</button>
    <button onclick="window.print()">PDF</button>
  </div>

  <aside class="notes-drawer" id="notesDrawer">
    <div class="notes-head">
      <span class="kicker sm">SPEAKER NOTES</span>
      <button onclick="toggleNotes()" style="background:transparent;border:1px solid #3D3D3D;color:#F5F5F5;font-family:Consolas,monospace;padding:4px 10px;cursor:pointer;">CLOSE</button>
    </div>
    <div class="notes-body" id="notesBody"></div>
  </aside>

<script>
  const notes = {notes_json};
  const slides = Array.from(document.querySelectorAll('.slide'));
  const total = slides.length;
  let current = 0;

  function scaleDeck() {{
    const s = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    document.getElementById('deckScaler').style.transform = `scale(${{s}})`;
  }}

  function show(idx) {{
    current = Math.max(0, Math.min(total - 1, idx));
    slides.forEach((el, i) => el.classList.toggle('active', i === current));
    document.getElementById('cCount').textContent =
      `${{String(current + 1).padStart(2, '0')}} / ${{String(total).padStart(2, '0')}}`;
    document.getElementById('notesBody').textContent = notes[current] || '';
  }}

  function next() {{ show(current + 1); }}
  function prev() {{ show(current - 1); }}
  function toggleNotes() {{ document.getElementById('notesDrawer').classList.toggle('open'); }}
  function toggleFS() {{
    if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
    else document.exitFullscreen?.();
  }}

  window.addEventListener('resize', scaleDeck);
  document.addEventListener('keydown', (e) => {{
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown' || e.key === ' ') {{ e.preventDefault(); next(); }}
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {{ e.preventDefault(); prev(); }}
    else if (e.key === 'Home') {{ show(0); }}
    else if (e.key === 'End') {{ show(total - 1); }}
    else if (e.key.toLowerCase() === 'n') {{ toggleNotes(); }}
    else if (e.key.toLowerCase() === 'f') {{ toggleFS(); }}
  }});

  scaleDeck();
  show(0);
</script>
</body>
</html>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"Saved HTML deck: {out_path} ({os.path.getsize(out_path):,} bytes)")

if __name__ == "__main__":
    build_html(os.path.join(os.getcwd(), "AWS_Zero_to_Builder_Mubashar_Ghazi.html"))

import os
from flask import Flask, render_template_string, make_response

app = Flask(__name__)

# --- الإعدادات الأساسية القابلة للتعديل بسهولة ---
ADSTERRA_DIRECT_LINKS = [
    "https://auctionr.org/4/67d3ead71b308f8710ec2a37290e7035",
    "https://asiafilm.org/4/7e38717e833469653b4829689fefb7a2",
    "https://auctionr.org/4/ebab6f78fa29a191514fed00aa160ace",
    "https://asiafilm.org/4/6e6550232dea79510c341eb99d50608a",
    "https://asiafilm.org/4/5253204a9c4977dcbf6ce48f5dda51fb",
    "https://auctionr.org/4/6bfa19f83ac495ec2ead3fa087d1f215"
]

REQUIRED_TASKS = 6
MIN_AD_VIEW_SECONDS = 15  # الحد الأدنى لبقاء الزائر في الإعلان لضمان احتساب الربح
SHARE_LINK = "https://t.me/joinchat/vaxveStqc3VkMDg0"
SHARE_MESSAGE = "🔥 סרטונים בלעדיים בחינם! 🔞 לצפייה מיידית 👇"
UNLOCK_REDIRECT_LINK = "https://t.me/+xuHrKOK59Y00YzZl"  # ضع هنا رابط الوجهة النهائية بعد إكمال 6/6

HTML_TEMPLATE = """
<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>התוכן הנסתר נעול 🔒</title>

    <!-- Telegram WebApp SDK -->
    <script src="https://telegram.org/js/telegram-web-app.js"></script>

    <!-- Google Fonts: Heebo -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Heebo:wght@500;700;900&display=swap" rel="stylesheet">

    <!-- Google Analytics -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-0H10SJLG8Y"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){dataLayer.push(arguments);}
      gtag('js', new Date());
      gtag('config', 'G-0H10SJLG8Y');
    </script>

    <style>
        :root {
            --bg-dark: #050811;
            --card-bg: #0f1526;
            --card-border: #1a233a;
            --primary-blue: #2563eb;
            --primary-blue-hover: #1d4ed8;
            --track-bg: #1e293b;
            --text-white: #ffffff;
            --text-muted: #94a3b8;
            --success-green: #16a34a;
            --success-green-hover: #15803d;
            --warn-amber: #f59e0b;
        }

        * {
            box-sizing: border-box;
            -webkit-tap-highlight-color: transparent;
            user-select: none;
        }

        body {
            margin: 0;
            padding: 16px;
            min-height: 100vh;
            background-color: var(--bg-dark);
            color: var(--text-white);
            font-family: 'Heebo', sans-serif;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .lock-card {
            width: 100%;
            max-width: 390px;
            background-color: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 20px;
            padding: 28px 22px;
            text-align: center;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.75);
        }

        .lock-title {
            font-size: 20px;
            font-weight: 900;
            margin: 0 0 20px 0;
            letter-spacing: 0.3px;
            color: var(--text-white);
            text-transform: uppercase;
        }

        .progress-track {
            width: 100%;
            height: 10px;
            background-color: var(--track-bg);
            border-radius: 999px;
            overflow: hidden;
            margin-bottom: 10px;
        }

        .progress-fill {
            height: 100%;
            width: 0%;
            background: linear-gradient(90deg, #3b82f6, #2563eb);
            border-radius: 999px;
            transition: width 0.4s cubic-bezier(0.22, 1, 0.36, 1), background 0.3s ease;
        }

        .progress-fill.completed {
            background: linear-gradient(90deg, #22c55e, #16a34a);
        }

        .stats-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 12px;
            font-weight: 700;
            color: var(--text-muted);
            margin-bottom: 20px;
            padding: 0 2px;
        }

        .status-notice {
            display: none;
            background: rgba(245, 158, 11, 0.12);
            border: 1px solid rgba(245, 158, 11, 0.35);
            color: #fbbf24;
            font-size: 12.5px;
            font-weight: 700;
            padding: 10px 12px;
            border-radius: 10px;
            margin-bottom: 14px;
            line-height: 1.4;
        }

        .btn {
            width: 100%;
            padding: 15px 18px;
            border-radius: 12px;
            font-family: 'Heebo', sans-serif;
            font-size: 15px;
            font-weight: 900;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            transition: transform 0.12s ease, background-color 0.2s ease, opacity 0.2s ease;
            border: none;
        }

        .btn:active:not(:disabled) {
            transform: scale(0.96);
        }

        .btn:disabled {
            opacity: 0.7;
            cursor: not-allowed;
        }

        .btn-share {
            background-color: var(--primary-blue);
            color: #ffffff;
            box-shadow: 0 4px 18px rgba(37, 99, 235, 0.35);
            margin-bottom: 12px;
        }

        .btn-share:hover:not(:disabled) {
            background-color: var(--primary-blue-hover);
        }

        .btn-unlock {
            background-color: #111726;
            color: var(--text-muted);
            border: 1px solid #232f46;
        }

        .btn-unlock.ready {
            background-color: var(--success-green);
            color: #ffffff;
            border-color: var(--success-green);
            box-shadow: 0 6px 22px rgba(22, 163, 74, 0.45);
        }

        .btn-unlock.ready:hover {
            background-color: var(--success-green-hover);
        }

        .loader-overlay {
            position: fixed;
            inset: 0;
            background: rgba(5, 8, 17, 0.55);
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 9999;
        }

        .loader-box {
            width: 76px;
            height: 76px;
            background-color: #161d2e;
            border: 1px solid #26324d;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.6);
        }

        .spinner {
            width: 32px;
            height: 32px;
            border: 3.5px solid rgba(255, 255, 255, 0.15);
            border-top-color: #ffffff;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body>

    <div class="lock-card">
        <h1 class="lock-title">המצלמה הנסתרת 🥵 נעולה</h1>

        <div class="progress-track">
            <div class="progress-fill" id="progressBar"></div>
        </div>

        <div class="stats-row">
            <span id="tasksCounter">0 / {{ required_tasks }} משימות</span>
            <span id="percentText">0% הושלם</span>
        </div>

        <div class="status-notice" id="statusNotice"></div>

        <button class="btn btn-share" id="shareBtn" onclick="handleShare()">
            <span id="shareBtnText">שתף 🥵</span>
        </button>

        <button class="btn btn-unlock" id="unlockBtn" onclick="handleUnlock()">
            <span id="unlockBtnText">פתיחת סרטונים (0/{{ required_tasks }})</span>
        </button>
    </div>

    <div class="loader-overlay" id="loaderOverlay">
        <div class="loader-box">
            <div class="spinner"></div>
        </div>
    </div>

    <script>
        const DIRECT_LINKS = {{ direct_links | tojson }};
        const REQUIRED_TASKS = {{ required_tasks }};
        const MIN_VIEW_MS = {{ min_view_seconds }} * 1000;
        const SHARE_LINK = {{ share_link | tojson }};
        const SHARE_MESSAGE = {{ share_message | tojson }};
        const UNLOCK_URL = {{ unlock_url | tojson }};

        let currentTasks = 0;
        let isWaiting = false;
        let pendingAdCheck = false;
        let adOpenedAt = 0;
        let fallbackTimer = null;

        const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
        if (tg) {
            tg.ready();
            tg.expand();
            if (tg.setHeaderColor) tg.setHeaderColor('#050811');
            if (tg.setBackgroundColor) tg.setBackgroundColor('#050811');
        }

        function triggerHaptic(style = 'medium') {
            try {
                if (tg && tg.HapticFeedback) {
                    if (style === 'success' || style === 'warning') {
                        tg.HapticFeedback.notificationOccurred(style);
                    } else {
                        tg.HapticFeedback.impactOccurred(style);
                    }
                } else if (navigator.vibrate) {
                    navigator.vibrate(40);
                }
            } catch (e) {}
        }

        function showNotice(msg) {
            const box = document.getElementById("statusNotice");
            if (!msg) {
                box.style.display = "none";
                box.textContent = "";
                return;
            }
            box.textContent = msg;
            box.style.display = "block";
        }

        // اختيار الرابط المباشر التالي بالتناوب مع منع التكرار في الكاش
        function getNextDirectLink() {
            if (!DIRECT_LINKS || DIRECT_LINKS.length === 0) return null;
            const index = currentTasks % DIRECT_LINKS.length;
            const baseUrl = DIRECT_LINKS[index];
            const sep = baseUrl.includes("?") ? "&" : "?";
            return `${baseUrl}${sep}t=${Date.now()}`;
        }

        function openAdSafely(url) {
            if (tg && tg.openLink) {
                // يفتح في متصفح تيليجرام الداخلي النظيف مع زر إغلاق X في الأعلى
                tg.openLink(url);
            } else {
                window.open(url, "_blank", "noopener,noreferrer");
            }
        }

        function finalizeAdVerification() {
            if (!pendingAdCheck) return;
            const elapsed = Date.now() - adOpenedAt;

            if (elapsed >= MIN_VIEW_MS) {
                pendingAdCheck = false;
                if (fallbackTimer) clearTimeout(fallbackTimer);
                isWaiting = false;
                showNotice(null);
                incrementTask(3);
            } else {
                // الزائر أغلق صفحة الإعلان بسرعة قبل اكتمال التحميل
                pendingAdCheck = false;
                if (fallbackTimer) clearTimeout(fallbackTimer);
                isWaiting = false;
                triggerHaptic('warning');
                showNotice("⚠️ יש להמתין 4 שניות לטעינת הדף כדי לאמת את הפתיחה! נסה שוב.");
                updateUI();
            }
        }

        // مراقبة عودة المستخدم للتطبيق بعد فتح رابط الإعلان
        document.addEventListener("visibilitychange", () => {
            if (document.visibilityState === "visible" && pendingAdCheck) {
                finalizeAdVerification();
            }
        });

        window.addEventListener("focus", () => {
            if (pendingAdCheck) {
                finalizeAdVerification();
            }
        });

        function updateUI() {
            const percent = Math.min(100, Math.round((currentTasks / REQUIRED_TASKS) * 100));
            const progressBar = document.getElementById("progressBar");
            const tasksCounter = document.getElementById("tasksCounter");
            const percentText = document.getElementById("percentText");
            const unlockBtn = document.getElementById("unlockBtn");
            const unlockBtnText = document.getElementById("unlockBtnText");

            progressBar.style.width = percent + "%";
            tasksCounter.textContent = `${currentTasks} / ${REQUIRED_TASKS} משימות`;
            percentText.textContent = `${percent}% הושלם`;

            if (currentTasks >= REQUIRED_TASKS) {
                progressBar.classList.add("completed");
                unlockBtn.classList.add("ready");
                unlockBtn.disabled = false;
                if (!isWaiting) {
                    unlockBtnText.textContent = "▶️ צפה בסרטון המלא עכשיו";
                }
            } else {
                progressBar.classList.remove("completed");
                unlockBtn.classList.remove("ready");
                unlockBtn.disabled = isWaiting;
                if (!isWaiting) {
                    unlockBtnText.textContent = `פתיחת סרטונים (${currentTasks}/${REQUIRED_TASKS})`;
                }
            }
        }

        function startCooldown(seconds) {
            if (currentTasks >= REQUIRED_TASKS) {
                isWaiting = false;
                updateUI();
                return;
            }

            isWaiting = true;
            const unlockBtn = document.getElementById("unlockBtn");
            const unlockBtnText = document.getElementById("unlockBtnText");
            unlockBtn.disabled = true;

            let timeLeft = seconds;
            unlockBtnText.textContent = `המתן ${timeLeft} שניות... (${currentTasks}/${REQUIRED_TASKS})`;

            const interval = setInterval(() => {
                timeLeft -= 1;
                if (timeLeft > 0) {
                    unlockBtnText.textContent = `המתן ${timeLeft} שניות... (${currentTasks}/${REQUIRED_TASKS})`;
                } else {
                    clearInterval(interval);
                    isWaiting = false;
                    unlockBtn.disabled = false;
                    updateUI();
                }
            }, 1000);
        }

        function incrementTask(cooldownSeconds = 3) {
            if (currentTasks < REQUIRED_TASKS) {
                currentTasks += 1;
                triggerHaptic('success');
                updateUI();
                startCooldown(cooldownSeconds);
            }
        }

        function handleShare() {
            showNotice(null);
            const fullShareText = `${SHARE_MESSAGE}\n${SHARE_LINK}`;
            const tgShareUrl = `https://t.me/share/url?url=%20&text=${encodeURIComponent(fullShareText)}`;

            if (tg && tg.openTelegramLink) {
                tg.openTelegramLink(tgShareUrl);
            } else {
                window.open(tgShareUrl, "_blank");
            }
        }

        function handleUnlock() {
            triggerHaptic('heavy');
            if (isWaiting) return;

            // عند اكتمال جميع المهام 6/6
            if (currentTasks >= REQUIRED_TASKS) {
                const loader = document.getElementById("loaderOverlay");
                loader.style.display = "flex";

                setTimeout(() => {
                    loader.style.display = "none";
                    if (UNLOCK_URL && UNLOCK_URL.trim() !== "") {
                        if (tg && tg.openTelegramLink && UNLOCK_URL.startsWith("https://t.me/")) {
                            tg.openTelegramLink(UNLOCK_URL);
                        } else {
                            window.location.href = UNLOCK_URL;
                        }
                    }
                }, 2000);
                return;
            }

            const adUrl = getNextDirectLink();
            if (!adUrl) {
                incrementTask(3);
                return;
            }

            showNotice(null);
            isWaiting = true;
            pendingAdCheck = true;
            adOpenedAt = Date.now();

            const unlockBtn = document.getElementById("unlockBtn");
            const unlockBtnText = document.getElementById("unlockBtnText");
            unlockBtn.disabled = true;
            unlockBtnText.textContent = "מאמת פתיחה... ⏳";

            openAdSafely(adUrl);

            // حماية إضافية في حال لم يُطلق المتصفح حدث العودة تلقائياً بعد 6 ثوانٍ
            fallbackTimer = setTimeout(() => {
                if (pendingAdCheck) {
                    finalizeAdVerification();
                }
            }, 6000);
        }

        updateUI();
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    response = make_response(render_template_string(
        HTML_TEMPLATE,
        direct_links=ADSTERRA_DIRECT_LINKS,
        required_tasks=REQUIRED_TASKS,
        min_view_seconds=MIN_AD_VIEW_SECONDS,
        share_link=SHARE_LINK,
        share_message=SHARE_MESSAGE,
        unlock_url=UNLOCK_REDIRECT_LINK
    ))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

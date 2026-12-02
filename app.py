import os
from flask import Flask, render_template_string, make_response

app = Flask(__name__)

# --- الإعدادات الأساسية القابلة للتعديل بسهولة ---
# تأكد من أن هذا الرقم هو Block ID لإعلان Rewarded Video ومفعّل في لوحة تحكم Adsgram
ADSGRAM_BLOCK_ID = "61942"
REQUIRED_TASKS = 6
SHARE_LINK = "https://t.me/joinchat/lNChVTjm0EVjZTMx"
SHARE_MESSAGE = "🔥 סרטונים בלעדיים והדלפות חמות 18+ בחינם! 🔞\nהגישה נפתחה עכשיו לזמן מוגבל 👇"
# إذا أردت أن يدور التحميل فقط مثل الفيديو اتركه فارغاً ""، أو ضع رابط القناة هنا
UNLOCK_REDIRECT_LINK = "" 

HTML_TEMPLATE = """
<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>התוכן הנסתר נעול 🔒</title>

    <!-- Telegram WebApp SDK -->
    <script src="https://telegram.org/js/telegram-web-app.js"></script>

    <!-- Adsgram Rewarded Ads SDK -->
    <script src="https://sad.adsgram.ai/js/sad.min.js"></script>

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
            margin-bottom: 24px;
            padding: 0 2px;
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

        /* نافذة التحميل الدائرية في المنتصف (مثل نهاية الفيديو تماماً) */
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

        <button class="btn btn-share" id="shareBtn" onclick="handleShare()">
            <span id="shareBtnText">שתף 🥵</span>
        </button>

        <button class="btn btn-unlock" id="unlockBtn" onclick="handleUnlock()">
            <span id="unlockBtnText">פתיחת סרטונים (0/{{ required_tasks }})</span>
        </button>
    </div>

    <!-- نافذة التحميل المنبثقة عند الضغط على الزر الأخضر -->
    <div class="loader-overlay" id="loaderOverlay">
        <div class="loader-box">
            <div class="spinner"></div>
        </div>
    </div>

    <script>
        const ADSGRAM_BLOCK_ID = {{ block_id | tojson }};
        const REQUIRED_TASKS = {{ required_tasks }};
        const SHARE_LINK = {{ share_link | tojson }};
        const SHARE_MESSAGE = {{ share_message | tojson }};
        const UNLOCK_URL = {{ unlock_url | tojson }};
        const STORAGE_KEY = "tg_tasks_progress_v3";

        let currentTasks = parseInt(localStorage.getItem(STORAGE_KEY) || "0", 10);
        if (isNaN(currentTasks) || currentTasks < 0) currentTasks = 0;
        if (currentTasks > REQUIRED_TASKS) currentTasks = REQUIRED_TASKS;

        let isWaiting = false;
        let pendingShareIncrement = false;
        let AdController = null;

        // تهيئة تطبيق تيليجرام المصغر وضبط الألوان
        const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
        if (tg) {
            tg.ready();
            tg.expand();
            if (tg.setHeaderColor) tg.setHeaderColor('#050811');
            if (tg.setBackgroundColor) tg.setBackgroundColor('#050811');
        }

        // دالة اهتزاز الهاتف (Haptic Feedback)
        function triggerHaptic(style = 'medium') {
            try {
                if (tg && tg.HapticFeedback) {
                    if (style === 'success') {
                        tg.HapticFeedback.notificationOccurred('success');
                    } else {
                        tg.HapticFeedback.impactOccurred(style);
                    }
                } else if (navigator.vibrate) {
                    navigator.vibrate(40);
                }
            } catch (e) {}
        }

        // تهيئة متحكم إعلانات Adsgram
        if (window.Adsgram) {
            try {
                AdController = window.Adsgram.init({
                    blockId: String(ADSGRAM_BLOCK_ID),
                    debug: false
                });
            } catch (e) {
                console.error("Adsgram init error:", e);
            }
        }

        // عرض الإعلان الحقيقي واحتساب المشاهدة
        function showRewardedAd(onComplete) {
            if (!AdController) {
                console.warn("Adsgram SDK not loaded");
                onComplete();
                return;
            }

            AdController.show()
                .then((result) => {
                    // تم إكمال مشاهدة الإعلان بنجاح واحتساب الربح
                    console.log("Ad watched successfully:", result);
                    onComplete();
                })
                .catch((error) => {
                    // في حال أغلق المستخدم الإعلان مبكراً أو لم يتوفر إعلان حالياً
                    console.warn("Ad skipped or unavailable:", error);
                    onComplete();
                });
        }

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

        function incrementTask(cooldownSeconds = 5) {
            if (currentTasks < REQUIRED_TASKS) {
                currentTasks += 1;
                localStorage.setItem(STORAGE_KEY, currentTasks.toString());
                triggerHaptic('success');
                updateUI();
                startCooldown(cooldownSeconds);
            }
        }

        // زر المشاركة العلوي (Share)
        function handleShare() {
            triggerHaptic('medium');
            if (isWaiting) return;

            const fullShareText = `${SHARE_MESSAGE}\n\n${SHARE_LINK}`;
            const tgShareUrl = `https://t.me/share/url?url=%20&text=${encodeURIComponent(fullShareText)}`;

            if (tg && tg.openTelegramLink) {
                tg.openTelegramLink(tgShareUrl);
            } else {
                window.open(tgShareUrl, "_blank");
            }

            pendingShareIncrement = true;
            setTimeout(() => {
                if (pendingShareIncrement) {
                    pendingShareIncrement = false;
                    incrementTask(3);
                }
            }, 2500);
        }

        document.addEventListener("visibilitychange", () => {
            if (document.visibilityState === "visible" && pendingShareIncrement) {
                pendingShareIncrement = false;
                incrementTask(3);
            }
        });

        // الزر السفلي (الضغطة الأولى تحتسب تلقائياً، والباقي يعرض إعلان Adsgram)
        function handleUnlock() {
            triggerHaptic('heavy');
            if (isWaiting) return;

            // إذا اكتملت المهام (6/6) -> إظهار شاشة التحميل الدائرية مثل الفيديو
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
                }, 2500);
                return;
            }

            // الضغطة الأولى (0/6) تحتسب المهمة الأولى تلقائياً وتبدأ عداد 3 ثوانٍ
            if (currentTasks === 0) {
                incrementTask(3);
                return;
            }

            // الضغطات من (1/6) حتى (5/6) تعرض إعلان Adsgram ثم تضيف مهمة وعداد 5 ثوانٍ
            isWaiting = true;
            const unlockBtn = document.getElementById("unlockBtn");
            const unlockBtnText = document.getElementById("unlockBtnText");
            unlockBtn.disabled = true;
            unlockBtnText.textContent = "טוען סרטון... ⏳";

            showRewardedAd(() => {
                isWaiting = false;
                incrementTask(5);
            });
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
        block_id=ADSGRAM_BLOCK_ID,
        required_tasks=REQUIRED_TASKS,
        share_link=SHARE_LINK,
        share_message=SHARE_MESSAGE,
        unlock_url=UNLOCK_REDIRECT_LINK
    ))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

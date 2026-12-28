# SUPY AI Web UI

واجهة محادثة عربية RTL بتصميم داكن، مستوحاة من أنماط تطبيقات المساعدين الحديثة دون نسخ العلامات أو الواجهات الخاصة.

## تشغيل الواجهة

افتح \`index.html\` محليًا أو استضف مجلد \`ui/\` كملفات ثابتة. من إعدادات الاتصال أدخل عنوان خادم SUPY AI ومفتاح \`SUPY_AI_API_KEY\`.

الواجهة تتصل بنقطة:
\`POST /v1/chat/completions\`

المحادثات تحفظ محليًا في متصفح المستخدم. مفتاح API يبقى في ذاكرة الصفحة فقط ولا يتم حفظه في Local Storage. لا تستخدم مفتاحًا حساسًا في موقع عام؛ شغّل الخادم خلف HTTPS وبوابة موثوقة.

## ملاحظات الحالة

هذه واجهة قابلة للاستخدام مع checkpoint محلي متوافق، وليست دليلًا على جودة النموذج. النموذج البحثي الحالي ضيق المجال وضعيف الأداء مقارنةً بـ Claude؛ لا تعرضه كبديل مكافئ.

## Browser connection / CORS

The API allows local development origins on ports 5500 and 5173 by default. For a hosted UI, set `SUPY_AI_CORS_ORIGINS` to a comma-separated list of exact trusted origins before starting the API. Do not use a wildcard for a public deployment. The browser client sends the bearer key only to the configured API.

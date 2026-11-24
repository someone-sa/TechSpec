
import json
from pathlib import Path

FILE = Path("questions.json")

with FILE.open("r", encoding="utf-8") as f:
    data = json.load(f)


def make_question(qid, stage, text, options, paths, priority=2,
                  diagnostic_type=None):
    question = {
        "id": qid,
        "stage": stage,
        "text": text,
        "options": [
            {
                "id": chr(65 + i),
                "text": option[0],
                **(
                    {"evidence": [
                        {"property": p, "strength": s}
                        for p, s in option[1].items()
                    ]}
                    if len(option) > 1 and option[1]
                    else {}
                ),
                **(
                    {"diagnostics": option[2]}
                    if len(option) > 2 and option[2]
                    else {}
                )
            }
            for i, option in enumerate(options)
        ],
        "selection": {
            "priority": priority,
            "eligible_paths": paths
        }
    }

    if diagnostic_type:
        question["diagnostic_type"] = diagnostic_type

    return question


S = ["software"]
D = ["data"]
I = ["infrastructure"]
C = ["security"]
U = ["design"]

questions = [

# ==================================================
# SOFTWARE DEVELOPMENT - 8 QUESTIONS
# ==================================================

make_question("S01", "deepening",
"عند بناء تطبيق جديد، أي جزء من العمل تفضل التركيز عليه؟",
[
("تصميم بنية التطبيق وتقسيمه إلى مكونات", {"system_design":3,"programming":2}),
("تنفيذ الوظائف البرمجية والتأكد من عملها", {"programming":3,"application_development":3}),
("بناء الصفحات والعناصر التي يتفاعل معها المستخدم", {"web_technologies":3,"ui_ux_design":2}),
("تطوير تجربة التطبيق على الهاتف وخصائصه", {"mobile_features":3,"application_development":3})
], S + U),

make_question("S02", "deepening",
"إذا كان التطبيق يعمل جيدًا على جهاز لكنه لا يعمل بالطريقة نفسها على جهاز آخر، ماذا تفضل أن تفعل؟",
[
("تحليل اختلاف البيئات والأجهزة وأسباب المشكلة", {"technical_investigation":3,"system_design":2}),
("مراجعة الشيفرة البرمجية وتعديل الأجزاء المتأثرة", {"programming":3,"application_development":2}),
("فحص اختلاف واجهات العرض وأحجام الشاشات", {"ui_ux_design":2,"mobile_features":3}),
("اختبار التوافق بين المتصفح وتقنيات الويب", {"web_technologies":3,"technical_investigation":2})
], S + U),

make_question("S03", "deepening",
"أردت إضافة ميزة جديدة إلى تطبيق موجود. أي جانب يجذبك أكثر؟",
[
("فهم طريقة عمل النظام وتحديد مكان إضافة الميزة", {"system_design":3,"programming":2}),
("كتابة المنطق البرمجي الذي ينفذ الميزة", {"programming":3,"algorithms":2}),
("تصميم طريقة تفاعل المستخدم مع الميزة", {"ui_ux_design":3,"application_development":2}),
("تكييف الميزة لتعمل بصورة مناسبة على الهاتف", {"mobile_features":3,"application_development":2})
], S + U),

make_question("S04", "deepening",
"تتكرر مشكلة في أحد التطبيقات بعد كل تحديث. ما العمل الذي تفضله؟",
[
("تتبع التغييرات البرمجية وتحديد سبب الخلل", {"technical_investigation":3,"programming":3}),
("مراجعة تصميم النظام لمنع تكرار المشكلة", {"system_design":3,"application_development":2}),
("اختبار الصفحات وسلوكها في المتصفحات المختلفة", {"web_technologies":3,"technical_investigation":2}),
("اختبار التطبيق على أجهزة وأنظمة تشغيل مختلفة", {"mobile_features":3,"technical_investigation":2})
], S + U),

make_question("S05", "deepening",
"إذا كان لديك وقت لبناء مشروع تقني قصير، أي فكرة تختار؟",
[
("نظام متكامل يتكون من وحدات مترابطة", {"system_design":3,"programming":2}),
("موقع يقدم خدمة تفاعلية عبر المتصفح", {"web_technologies":3,"ui_ux_design":2}),
("تطبيق هاتف يقدم خدمة يومية", {"mobile_features":3,"application_development":3}),
("أداة برمجية تنفذ مهمة محددة بكفاءة", {"programming":3,"algorithms":2})
], S + U),

make_question("S06", "deepening",
"أثناء تنفيذ مشروع برمجي، أي تحدٍّ تفضل التعامل معه؟",
[
("تنظيم المكونات والعلاقات بينها", {"system_design":3,"algorithms":1}),
("حل مشكلة منطقية في الخوارزمية", {"algorithms":3,"programming":2}),
("تحسين سهولة الاستخدام وتدفق التفاعل", {"ui_ux_design":3}),
("ضمان عمل التطبيق على أجهزة مختلفة", {"mobile_features":3,"application_development":2})
], S + U),

make_question("S07", "deepening",
"عندما تختار تقنية لمشروع جديد، ما العامل الذي تهتم به أكثر؟",
[
("مدى ملاءمتها لبناء نظام قابل للتوسع والصيانة", {"system_design":3}),
("قدرتها على تنفيذ الوظائف والخوارزميات المطلوبة", {"programming":3,"algorithms":2}),
("دعمها لتقنيات المتصفح والواجهات", {"web_technologies":3}),
("دعمها لخصائص الأجهزة والهواتف", {"mobile_features":3})
], S + U),

make_question("S08", "deepening",
"بعد إطلاق تطبيق ناجح، أي عمل تفضل الاستمرار فيه؟",
[
("إعادة تنظيم الشيفرة وتحسين بنية النظام", {"system_design":3,"programming":2}),
("إضافة صفحات وخدمات ويب جديدة", {"web_technologies":3,"application_development":2}),
("إضافة خصائص وتجارب جديدة لمستخدمي الهاتف", {"mobile_features":3,"ui_ux_design":2}),
("تحسين الكفاءة وإصلاح المشكلات البرمجية", {"algorithms":2,"technical_investigation":3})
], S + U),

# ==================================================
# DATA AND INTELLIGENT SYSTEMS - 8 QUESTIONS
# ==================================================

make_question("D01", "deepening",
"أمامك مجموعة بيانات كبيرة عن استخدام خدمة إلكترونية. ما الذي تفضل فعله؟",
[
("استخراج الأنماط والعلاقات بين البيانات", {"data_analysis":3,"statistics":2}),
("بناء نموذج يتوقع سلوك المستخدمين", {"intelligent_models":3,"mathematics":2}),
("تنظيف البيانات وتجهيزها للتحليل", {"data_analysis":3,"programming":1}),
("دراسة موثوقية البيانات ومصادرها", {"statistics":2,"technical_investigation":2})
], D),

make_question("D02", "deepening",
"إذا طُلب منك توقع عدد المستخدمين في الشهر القادم، ما النهج الأقرب إليك؟",
[
("تحليل البيانات السابقة واكتشاف الاتجاهات", {"data_analysis":3,"statistics":3}),
("تجربة نماذج تنبؤية ومقارنة أدائها", {"intelligent_models":3,"algorithms":2}),
("فهم العوامل الرياضية التي تؤثر في التوقع", {"mathematics":3,"statistics":2}),
("بناء أداة تجمع البيانات وتحدث التوقع تلقائيًا", {"programming":2,"automation":3})
], D),

make_question("D03", "deepening",
"بنيت نموذجًا ذكيًا لكنه لا يعطي نتائج جيدة. ما الذي تفضل فحصه؟",
[
("جودة البيانات وتوزيعها", {"data_analysis":3,"statistics":2}),
("طريقة تعلم النموذج وإعداداته", {"intelligent_models":3,"mathematics":2}),
("الخوارزمية المستخدمة وكفاءتها", {"algorithms":3,"programming":2}),
("طريقة الاختبار ومصداقية النتائج", {"technical_investigation":2,"statistics":3})
], D),

make_question("D04", "deepening",
"ظهرت نتيجة غير متوقعة في تقرير تحليلي. ما أول ما تود معرفته؟",
[
("ما النمط الذي أدى إلى هذه النتيجة؟", {"data_analysis":3,"statistics":2}),
("هل توجد علاقة رياضية تفسر النتيجة؟", {"mathematics":3,"statistics":2}),
("هل يمكن لنموذج ذكي تفسير هذا السلوك؟", {"intelligent_models":3,"data_analysis":2}),
("هل توجد مشكلة في معالجة البيانات؟", {"programming":2,"technical_investigation":3})
], D),

make_question("D05", "deepening",
"أي مهمة تبدو أكثر جذبًا لك في مشروع يتعامل مع الصور؟",
[
("تحليل خصائص الصور واستخراج المعلومات منها", {"data_analysis":3}),
("تطوير نموذج يتعرف على محتوى الصور", {"intelligent_models":3,"algorithms":2}),
("فهم العمليات الرياضية وراء معالجة الصور", {"mathematics":3,"algorithms":2}),
("بناء تطبيق يستخدم نتائج التعرف على الصور", {"programming":2,"application_development":2})
], D),

make_question("D06", "deepening",
"إذا واجهت مشكلة في تفسير مجموعة أرقام، ما الذي تفضل القيام به؟",
[
("حساب المقاييس الإحصائية ومقارنة التوزيعات", {"statistics":3,"data_analysis":2}),
("البحث عن علاقات رياضية بين المتغيرات", {"mathematics":3}),
("تصوير البيانات واكتشاف الأنماط بصريًا", {"data_analysis":3}),
("كتابة برنامج يساعد على معالجة الأرقام", {"programming":3,"automation":1})
], D),

make_question("D07", "deepening",
"تريد تحسين نظام يتوقع الطلب على منتج. أي جانب تختار؟",
[
("تحسين البيانات التي يعتمد عليها النظام", {"data_analysis":3,"statistics":2}),
("تجربة نماذج تعلم مختلفة", {"intelligent_models":3}),
("تحسين الخوارزمية المستخدمة في التوقع", {"algorithms":3,"mathematics":2}),
("أتمتة تحديث البيانات وإعادة تشغيل التوقع", {"automation":3,"programming":2})
], D),

make_question("D08", "deepening",
"اكتشفت أن مؤسسة تمتلك بيانات كثيرة لكنها لا تستفيد منها. ما الذي تود فعله؟",
[
("تحليل البيانات لاستخراج معلومات مفيدة", {"data_analysis":3}),
("تطوير نماذج تكشف أنماطًا أو تتنبأ بنتائج", {"intelligent_models":3,"statistics":1}),
("دراسة الخصائص الرياضية والإحصائية للبيانات", {"mathematics":2,"statistics":3}),
("بناء أدوات لمعالجة البيانات بصورة آلية", {"programming":2,"automation":3})
], D),

# ==================================================
# INFRASTRUCTURE AND NETWORKING - 8 QUESTIONS
# ==================================================

make_question("I01", "deepening",
"توقفت خدمة إلكترونية عن العمل بسبب مشكلة في البيئة التي تستضيفها. ما الذي تفضل فحصه؟",
[
("اتصال الأجهزة والخوادم ببعضها", {"networking":3,"technical_investigation":2}),
("موارد الخادم والذاكرة والمعالجة", {"infrastructure":3}),
("إعدادات النشر وتشغيل الخدمات", {"infrastructure":3,"automation":2}),
("تصميم النظام وتوزيع مكوناته", {"system_design":3})
], I),

make_question("I02", "deepening",
"ارتفع عدد مستخدمي خدمة إلكترونية بصورة كبيرة. أي تحدٍّ يثير اهتمامك؟",
[
("توزيع الطلبات على عدة خوادم", {"infrastructure":3,"system_design":3}),
("تحسين الاتصال وسرعة نقل البيانات", {"networking":3}),
("أتمتة إنشاء الموارد وإدارتها", {"automation":3,"infrastructure":2}),
("مراجعة حماية البنية والخدمات", {"security":2,"infrastructure":2})
], I),

make_question("I03", "deepening",
"إذا طُلب منك إعداد بيئة تقنية لمشروع جديد، أي جزء تفضل تنفيذه؟",
[
("إعداد الشبكة والاتصالات بين الأجهزة", {"networking":3}),
("إعداد الخوادم وأنظمة التشغيل والموارد", {"infrastructure":3}),
("بناء بيئة سحابية قابلة للتوسع", {"infrastructure":3,"system_design":2}),
("إنشاء إجراءات تلقائية للنشر والتشغيل", {"automation":3,"programming":1})
], I),

make_question("I04", "deepening",
"لاحظت بطئًا في نقل البيانات بين موقعين. ما الذي تفضل دراسته؟",
[
("مسارات الاتصال وأداء الشبكة", {"networking":3,"technical_investigation":2}),
("قدرات الأجهزة والخوادم المستخدمة", {"infrastructure":3}),
("طريقة تصميم النظام وتوزيع الخدمات", {"system_design":3}),
("أدوات مراقبة الأداء وجمع القياسات", {"automation":2,"data_analysis":1})
], I),

make_question("I05", "deepening",
"أمامك خياران لتشغيل نظام جديد. أي عامل تود تحليله أكثر؟",
[
("تصميم الشبكة والاتصال بين المكونات", {"networking":3,"system_design":2}),
("اختيار الموارد والبنية المناسبة للتشغيل", {"infrastructure":3}),
("إمكانية زيادة الموارد عند ارتفاع الطلب", {"infrastructure":3,"system_design":3}),
("سهولة إدارة التشغيل والنشر آليًا", {"automation":3})
], I),

make_question("I06", "deepening",
"في بيئة تتكون من خدمات موزعة على عدة خوادم، حدث خلل. ما الذي تفضل تتبعه؟",
[
("الاتصال بين الخدمات ومسارات البيانات", {"networking":3,"technical_investigation":2}),
("توزيع الموارد وحالة الخوادم", {"infrastructure":3}),
("اعتماد المكونات بعضها على بعض", {"system_design":3}),
("السجلات والتنبيهات التي تكشف سبب المشكلة", {"technical_investigation":3,"automation":1})
], I),

make_question("I07", "deepening",
"أي تجربة عملية تفضل تنفيذها لتعلم مجال البنية التحتية؟",
[
("بناء شبكة صغيرة وربط أجهزتها", {"networking":3}),
("إعداد خادم وتشغيل خدمات عليه", {"infrastructure":3}),
("إنشاء بيئة سحابية ونشر تطبيق فيها", {"infrastructure":3,"system_design":2}),
("أتمتة إعداد الخوادم ومراقبتها", {"automation":3,"infrastructure":2})
], I),

make_question("I08", "deepening",
"إذا أصبحت مسؤولًا عن تحسين بنية تقنية قائمة، ما الذي ستبدأ به؟",
[
("تحليل الشبكة وتحسين الاتصال", {"networking":3}),
("تحسين موارد الخوادم والتخزين", {"infrastructure":3}),
("إعادة تصميم البنية لتكون أكثر مرونة", {"system_design":3,"infrastructure":2}),
("أتمتة الصيانة والمراقبة", {"automation":3,"technical_investigation":1})
], I),

# ==================================================
# SECURITY AND TECHNICAL INVESTIGATION - 8 QUESTIONS
# ==================================================

make_question("C01", "deepening",
"لاحظت نشاطًا غير معتاد في نظام تستخدمه مؤسسة. ما الذي تفضل فعله؟",
[
("تحليل السجلات لمعرفة مصدر النشاط", {"technical_investigation":3}),
("فحص احتمالات الاختراق ونقاط الضعف", {"security":3}),
("تتبع الاتصال بين الأجهزة والخدمات", {"networking":2,"technical_investigation":2}),
("مراجعة طريقة تصميم النظام وصلاحياته", {"system_design":2,"security":2})
], C),

make_question("C02", "deepening",
"طُلب منك تقييم نظام جديد قبل السماح باستخدامه. ما المهمة الأقرب لاهتمامك؟",
[
("اختبار نقاط الضعف المحتملة ضمن تصريح واضح", {"security":3,"technical_investigation":2}),
("فحص سلوك النظام والتأكد من سلامة وظائفه", {"technical_investigation":3}),
("مراجعة تصميم النظام والصلاحيات", {"system_design":2,"security":3}),
("تحليل الاتصالات والخدمات التي يعتمد عليها", {"networking":2,"security":2})
], C),

make_question("C03", "deepening",
"وقعت حادثة أمنية في مؤسسة. أي جانب تفضل العمل عليه؟",
[
("تحديد ما حدث وكيف بدأ الحادث", {"technical_investigation":3}),
("احتواء الخطر وتقليل أثره", {"security":3}),
("تحليل السجلات والأدلة الرقمية", {"technical_investigation":3,"programming":1}),
("مراجعة البنية لتجنب تكرار الحادث", {"system_design":2,"infrastructure":2})
], C),

make_question("C04", "deepening",
"إذا كنت تعمل على حماية معلومات مؤسسة، ما الذي تفضل التركيز عليه؟",
[
("تحديد المخاطر ونقاط الضعف", {"security":3}),
("تصميم ضوابط الحماية والصلاحيات", {"security":3,"system_design":2}),
("مراقبة الأنشطة واكتشاف السلوك غير المعتاد", {"technical_investigation":3,"security":2}),
("حماية الاتصالات بين الأجهزة والخدمات", {"networking":2,"security":3})
], C),

make_question("C05", "deepening",
"أثناء اختبار نظام بإذن من مالكه، اكتشفت نقطة ضعف. ما الذي يهمك أكثر؟",
[
("فهم سبب وجود نقطة الضعف", {"technical_investigation":3}),
("تقييم أثرها والمخاطر الناتجة عنها", {"security":3}),
("اختبار مدى إمكانية استغلالها ضمن نطاق التصريح", {"security":3,"technical_investigation":2}),
("اقتراح تعديل في تصميم النظام لمعالجتها", {"system_design":2,"programming":1})
], C),

make_question("C06", "deepening",
"تتكرر مشكلة أمنية رغم إصلاحها أكثر من مرة. ما الذي تفضل دراسته؟",
[
("الأسباب الجذرية التي تؤدي إلى تكرارها", {"technical_investigation":3}),
("السياسات والإجراءات الأمنية المتبعة", {"security":3}),
("الخلل البرمجي الذي يسمح بظهورها", {"programming":2,"security":2}),
("البنية والاتصالات التي تتأثر بالمشكلة", {"system_design":2,"networking":2})
], C),

make_question("C07", "deepening",
"أي مشروع عملي يبدو أكثر جذبًا لك؟",
[
("إنشاء نظام لمراقبة الأحداث والتنبيهات الأمنية", {"security":3,"automation":2}),
("تحليل سجلات رقمية واستخراج تسلسل الأحداث", {"technical_investigation":3,"data_analysis":1}),
("فحص تطبيق بحثًا عن ثغرات ضمن بيئة تدريبية", {"security":3}),
("اختبار إعدادات شبكة وخدمات للتأكد من سلامتها", {"networking":2,"security":3})
], C),

make_question("C08", "deepening",
"قرأت تقريرًا تقنيًا عن حادث أمني معقد. أي جزء ستبحث عنه أولًا؟",
[
("تسلسل الأحداث والأدلة التي تم جمعها", {"technical_investigation":3}),
("نوع الثغرات والمخاطر الأمنية", {"security":3}),
("الأنظمة والشبكات التي تأثرت", {"networking":2,"infrastructure":2}),
("الإجراءات التي تمنع تكرار الحادث", {"security":2,"system_design":2})
], C),

# ==================================================
# DESIGN AND USER EXPERIENCE - 8 QUESTIONS
# ==================================================

make_question("U01", "deepening",
"استخدمت تطبيقًا يصعب فهم طريقة التعامل معه. ما الذي تود تحسينه؟",
[
("ترتيب العناصر وطريقة عرض المعلومات", {"ui_ux_design":3}),
("تدفق الخطوات التي يمر بها المستخدم", {"ui_ux_design":3,"system_design":1}),
("تنفيذ التعديلات البرمجية المطلوبة", {"programming":2,"application_development":2}),
("توافق الواجهة مع مختلف الشاشات", {"web_technologies":2,"mobile_features":2})
], U + S),

make_question("U02", "deepening",
"طُلب منك تصميم خدمة رقمية جديدة. أي مرحلة تفضل البدء بها؟",
[
("فهم احتياجات المستخدمين ومشكلاتهم", {"ui_ux_design":3}),
("رسم شكل الواجهة وتوزيع العناصر", {"ui_ux_design":3}),
("تحديد الوظائف والمكونات التي تحتاجها الخدمة", {"system_design":3}),
("تنفيذ نموذج أولي قابل للتجربة", {"programming":2,"application_development":2})
], U + S),

make_question("U03", "deepening",
"حصلت على آراء متناقضة من مستخدمي تطبيق. ما الذي تفضل فعله؟",
[
("دراسة احتياجات المستخدمين وسياق استخدامهم", {"ui_ux_design":3}),
("مقارنة الآراء والبحث عن أنماط متكررة", {"data_analysis":2,"ui_ux_design":2}),
("تجربة أكثر من تصميم لمعرفة الأنسب", {"ui_ux_design":3}),
("تحليل القيود التقنية قبل اختيار التعديل", {"system_design":2,"programming":1})
], U + S + D),

make_question("U04", "deepening",
"إذا طُلب منك تطوير واجهة تطبيق، ما الجانب الذي تفضل العمل عليه؟",
[
("الألوان والخطوط وترتيب العناصر", {"ui_ux_design":3}),
("التفاعل والاستجابة عند استخدام الواجهة", {"ui_ux_design":2,"programming":2}),
("تنفيذ الواجهة باستخدام تقنيات الويب", {"web_technologies":3,"programming":2}),
("تكييف الواجهة مع خصائص الهاتف", {"mobile_features":3,"ui_ux_design":2})
], U + S),

make_question("U05", "deepening",
"أثناء تجربة منتج رقمي، ما الذي تلاحظه بصورة أكبر؟",
[
("مدى سهولة فهم الخطوات", {"ui_ux_design":3}),
("مدى وضوح المعلومات المعروضة", {"ui_ux_design":2,"data_analysis":1}),
("سرعة الاستجابة وصحة الوظائف", {"programming":2,"technical_investigation":2}),
("مدى توافق المنتج مع الجهاز المستخدم", {"mobile_features":2,"web_technologies":2})
], U + S),

make_question("U06", "deepening",
"أردت التأكد من أن تصميمًا جديدًا مناسب للمستخدمين. ما التجربة التي تفضلها؟",
[
("مراقبة مستخدمين أثناء تنفيذ مهام محددة", {"ui_ux_design":3}),
("مقارنة نتائج استخدام تصميمين مختلفين", {"data_analysis":2,"ui_ux_design":2}),
("اختبار الوظائف والتفاعلات برمجيًا", {"programming":2,"technical_investigation":2}),
("تحليل أداء الواجهة على أجهزة مختلفة", {"mobile_features":2,"web_technologies":2})
], U + S + D),

make_question("U07", "deepening",
"إذا أردت تعلم مجال تصميم تجربة المستخدم، أي نشاط تختار؟",
[
("دراسة سلوك المستخدم واحتياجاته", {"ui_ux_design":3}),
("رسم نماذج أولية للواجهات", {"ui_ux_design":3}),
("تحويل التصميم إلى واجهة تعمل فعليًا", {"programming":2,"web_technologies":2}),
("تحليل نتائج تجارب الاستخدام", {"data_analysis":2,"ui_ux_design":2})
], U + S),

make_question("U08", "deepening",
"أمامك منتج رقمي غير مكتمل. أي مساهمة تفضل تقديمها؟",
[
("تحسين تجربة المستخدم وتسهيل استخدام المنتج", {"ui_ux_design":3}),
("تحديد الوظائف والمكونات التي يجب إضافتها", {"system_design":2,"application_development":2}),
("تنفيذ الوظائف البرمجية الناقصة", {"programming":3}),
("تحليل ملاحظات المستخدمين لتحديد الأولويات", {"data_analysis":2,"ui_ux_design":2})
], U + S + D)

]


# ==================================================
# VALIDATION QUESTIONS - 12 QUESTIONS
# ==================================================

validation_questions = [

make_question("V01", "validation",
"عندما تواجه نشاطًا تقنيًا لم تجربه من قبل، كيف تتعامل معه غالبًا؟",
[
("أبحث عن فرصة لتجربته بنفسي", {}, {"experience": "unknown"}),
("أتعرف على أساسياته أولًا ثم أجربه", {}, {"experience": "low"}),
("أفضل مشاهدة تجربة عملية قبل المشاركة", {}, {"experience": "none"}),
("لا أستطيع الحكم قبل معرفة تفاصيل النشاط", {}, {"experience": "unknown"})
], S + D + I + C + U, 3, "experience"),

make_question("V02", "validation",
"ما مدى تجربتك السابقة مع النشاط الذي اخترته في إجاباتك؟",
[
("مارسته عدة مرات", {}, {"experience": "high"}),
("جربت بعض أجزائه فقط", {}, {"experience": "low"}),
("شاهدت الآخرين يمارسونه دون تجربته", {}, {"experience": "none"}),
("لم أتعرف عليه من قبل", {}, {"experience": "unknown"})
], S + D + I + C + U, 3, "experience"),

make_question("V03", "validation",
"إذا كانت المهمة التقنية صعبة لكنها تثير فضولك، ماذا تفعل؟",
[
("أواصل المحاولة حتى أفهمها", {}, {"difficulty_response": "persist"}),
("أطلب مساعدة ثم أتابع العمل", {}, {"difficulty_response": "seek_help"}),
("أستمر إذا شعرت أن النتيجة تستحق الجهد", {}, {"difficulty_response": "conditional"}),
("أفضل الانتقال إلى مهمة أخرى", {}, {"difficulty_response": "withdraw"})
], S + D + I + C + U, 3, "difficulty"),

make_question("V04", "validation",
"إذا واجهت المشكلة نفسها عدة مرات أثناء العمل، ما شعورك الأقرب؟",
[
("أستمتع بالبحث عن السبب الجذري", {}, {"fatigue": "low", "aversion": "low"}),
("أشعر بالإحباط لكن أرغب في حلها", {}, {"fatigue": "medium", "aversion": "low"}),
("أفقد اهتمامي إذا تكررت دون تقدم", {}, {"fatigue": "high", "aversion": "uncertain"}),
("أفضل المهام التي تظهر نتائجها بسرعة", {}, {"fatigue": "uncertain", "aversion": "uncertain"})
], S + D + I + C, 3, "fatigue"),

make_question("V05", "validation",
"إذا كان بإمكانك اختيار مهمة يومية في فريق تقني، ماذا تختار؟",
[
("بناء وظائف أو أدوات جديدة", {}, {"preference": "building"}),
("تحليل معلومات واستخراج نتائج", {}, {"preference": "analysis"}),
("متابعة البنية والخدمات والتأكد من استقرارها", {}, {"preference": "operations"}),
("التحقيق في المشكلات والمخاطر", {}, {"preference": "investigation"})
], S + D + I + C, 2, "preference"),

make_question("V06", "validation",
"أي نوع من المهام قد يستهلك طاقتك أكثر حتى لو كنت قادرًا على إنجازه؟",
[
("تنفيذ تفاصيل برمجية متكررة لفترة طويلة", {}, {"fatigue": "high", "fatigue_type": "repetitive_work"}),
("تحليل مشكلات غامضة دون نتائج واضحة", {}, {"fatigue": "high", "fatigue_type": "ambiguity"}),
("متابعة إعدادات وأجهزة وخدمات كثيرة", {}, {"fatigue": "high", "fatigue_type": "operations"}),
("التعامل مع تغييرات متكررة في متطلبات التصميم", {}, {"fatigue": "high", "fatigue_type": "changing_requirements"})
], S + D + I + C + U, 2, "fatigue"),

make_question("V07", "validation",
"بعد معرفة طبيعة الأنشطة التالية، أيها أقل رغبة لديك في تكراره؟",
[
("تنفيذ تفاصيل برمجية واختبارها", {}, {"aversion_area": "software"}),
("تحليل البيانات ومراجعة النتائج", {}, {"aversion_area": "data"}),
("إعداد الأجهزة والخدمات ومتابعتها", {}, {"aversion_area": "infrastructure"}),
("فحص الأنظمة والبحث عن المخاطر", {}, {"aversion_area": "security"})
], S + D + I + C, 3, "aversion"),

make_question("V08", "validation",
"أي بيئة عمل تبدو أقل ملاءمة لطريقتك المفضلة في العمل؟",
[
("بيئة تركز على بناء المنتجات والوظائف", {}, {"environment_aversion": "building"}),
("بيئة تركز على تحليل البيانات والنتائج", {}, {"environment_aversion": "analysis"}),
("بيئة تركز على تشغيل البنية ومراقبتها", {}, {"environment_aversion": "operations"}),
("بيئة تركز على التحقيق والمخاطر الأمنية", {}, {"environment_aversion": "investigation"})
], S + D + I + C, 2, "aversion"),

make_question("V09", "validation",
"إذا عملت على مشروع طويل، ما الذي يساعدك أكثر على الاستمرار؟",
[
("رؤية المنتج يتطور ويصبح قابلًا للاستخدام", {}, {"motivation": "product_progress"}),
("اكتشاف معلومات ونتائج لم تكن واضحة", {}, {"motivation": "discovery"}),
("تحسين الكفاءة والأداء تدريجيًا", {}, {"motivation": "optimization"}),
("حل مشكلة معقدة والوصول إلى سببها", {}, {"motivation": "problem_solving"})
], S + D + I + C + U, 2, "motivation"),

make_question("V10", "validation",
"كيف تنظر إلى تعلم تقنيات جديدة بصورة مستمرة؟",
[
("أجده ممتعًا وأبحث عن فرص للتعلم", {}, {"learning_attitude": "positive"}),
("أتقبله عندما يكون مرتبطًا بمشروع أعمل عليه", {}, {"learning_attitude": "conditional"}),
("أفضل الاستقرار على أدوات وتقنيات أعرفها", {}, {"learning_attitude": "stable"}),
("لا أستطيع الحكم قبل معرفة المجال", {}, {"learning_attitude": "unknown"})
], S + D + I + C + U, 2, "learning_attitude"),

make_question("V11", "validation",
"إذا عُرضت عليك فرصة لتجربة نشاط تقني لم تختره سابقًا، ماذا تفعل؟",
[
("أجربه لأعرف إن كان مناسبًا لي", {}, {"openness": "high"}),
("أجربه إذا كان مرتبطًا بمجال يهمني", {}, {"openness": "conditional"}),
("أفضل عدم تجربته حاليًا", {}, {"openness": "low"}),
("أحتاج إلى معرفة تفاصيله قبل اتخاذ القرار", {}, {"openness": "unknown"})
], S + D + I + C + U, 2, "openness"),

make_question("V12", "validation",
"بعد تجربة نشاط تقني جديد، ما النتيجة التي تجعلك ترغب في الاستمرار؟",
[
("أشعر أن النشاط ممتع رغم صعوبته", {}, {"post_experience": "enjoyment"}),
("أستمتع به وأرغب في تطوير مستواي", {}, {"post_experience": "engagement"}),
("أستمر لأنني أريد إتقانه حتى لو لم يكن ممتعًا دائمًا", {}, {"post_experience": "mastery"}),
("أفضّل الأنشطة التي تتطلب جهدًا أقل", {}, {"post_experience": "low_effort"})
], S + D + I + C + U, 2, "post_experience")

]

questions.extend(validation_questions)


# ==================================================
# SAFE INSERTION
# ==================================================

existing_ids = {q["id"] for q in data["questions"]}
new_ids = [q["id"] for q in questions]

duplicates = existing_ids.intersection(new_ids)

if duplicates:
    raise ValueError(f"Duplicate question IDs: {sorted(duplicates)}")

data["questions"].extend(questions)

with FILE.open("w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

print("Questions added successfully.")
print("Total questions:", len(data["questions"]))

from collections import Counter
print("Questions by stage:", dict(Counter(
    q["stage"] for q in data["questions"]
)))

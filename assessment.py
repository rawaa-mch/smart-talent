def analyze_score(score):
    if score > 80:
        return "ممتاز! خطة التعلم: VR Advanced + مشاريع متقدمة"
    elif score >= 50:
        return "جيد. خطة التعلم: كورسات متقدمة + mentorship"
    else:
        return "يحتاج تحسين. خطة التعلم: VR Basic + كورسات أساسية"

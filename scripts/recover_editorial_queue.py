#!/usr/bin/env python3
from __future__ import annotations

from datetime import date, datetime, timedelta
import html
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CADENCE = ROOT / "data" / "editorial_cadence.json"
INDEX = ROOT / "index.html"
SITEMAP = ROOT / "sitemap.xml"
SITE_URL = "https://career.hdnjapan.com"

PARTNERS = (
    ("jac_recruitment", "accesstrade_290807", "JAC Recruitment", "https://h.accesstrade.net/sp/cc?rk=01004u3700oxbh", "https://h.accesstrade.net/sp/rr?rk=01004u3700oxbh"),
    ("enworld", "accesstrade_961674", "エンワールド", "https://h.accesstrade.net/sp/cc?rk=0100o60a00oxbh", "https://h.accesstrade.net/sp/rr?rk=0100o60a00oxbh"),
    ("enworld_it_saas", "accesstrade_994914", "エンワールド（IT・SaaS向け）", "https://h.accesstrade.net/sp/cc?rk=0100ong600oxbh", "https://h.accesstrade.net/sp/rr?rk=0100ong600oxbh"),
    ("robert_walters", "accesstrade_987767", "ロバート・ウォルターズ", "https://h.accesstrade.net/sp/cc?rk=0100ojgk00oxbh", "https://h.accesstrade.net/sp/rr?rk=0100ojgk00oxbh"),
)

TOPICS = {
    "career-agent-comparison-framework": {"section_copy":[{"ja": ["求人の多さは、担当者が持つ在庫の多さでもあります。経験がどの役割や報酬帯で評価されるかとは分けて受け止めます。", "件数が多い先を有力と決めつけず、紹介が狙う役割と報酬帯に合うかを確認します。合わない紹介は在庫との不一致として扱います。"], "en": ["A long list of introductions often reflects the inventory a recruiter holds at that moment. It is separate from how your experience is valued across markets, role levels, and compensation bands, and the two should never be merged.", "Judge each introduction against the role and band you actually target. A mismatch says something about available inventory, not necessarily about your value, and treating it that way keeps your reading of the market accurate."]}, {"ja": ["紹介が来ない週があっても、能力まで否定されたわけではありません。顧客の事情やタイミング、勤務地、契約形態で反応は変わります。", "一社の沈黙で結論を急がず、複数の経路で同じ見せ方を試します。共通する反応だけを強いシグナルとして受け止めます。"], "en": ["A week with no introductions does not mean the market has judged your capability at zero. Client circumstances, timing, location, and contract type all change how any single agency responds to the same profile.", "Avoid drawing conclusions from one silent channel. Test the same positioning through several routes, and treat only the responses that repeat across channels as strong signals worth acting on."]}, {"ja": ["成果、判断、複雑性、影響、再現性の五つで各社をそろえて比べます。何を選び、どのリスクを引き受けたかで整理します。", "各社に同じ五つの軸で説明し、反応の違いを見ます。軸がそろえば、件数の差に振り回されず、評価の差を比べられます。"], "en": ["Break the comparison into five dimensions: outcomes, decisions, complexity, impact, and reproducibility. Organise your record around what you chose, what you set aside, and which risks you accepted, rather than around task volume alone.", "Present the same five dimensions to every agency and note where reactions differ. With a shared framework, differences in assessment become specific and comparable, instead of being hidden behind introduction counts."]}, {"ja": ["担当者には評価の根拠を質問します。どの実績に反応したのか、どの役割や報酬帯を想定しているのかで、見立ての精度が見えます。", "根拠が曖昧な場合は、不足している証拠や伝え方も併せて聞きます。理由を聞くことで、次までに直す点が明確になります。"], "en": ["In each meeting, ask directly for the basis of the evaluation. Which achievements prompted the response, which role level was assumed, and which compensation band was in mind all reveal how precise the assessment really is.", "When the reasoning sounds vague, ask what evidence is missing or how your experience should be presented differently. Reasons, not impressions, tell you exactly what to improve before the next conversation."]}, {"ja": ["面談後には、想定された役割、報酬帯、反応した実績、見送りの理由を同じ形式で記録します。記録が残れば、見立ての差が分かります。", "差が大きい項目こそ重要な手がかりです。評価が割れた理由を次の面談で確認すれば、伝え方や市場の修正に活かせます。"], "en": ["After each meeting, record the assumed role, compensation band, achievements that drew interest, and reasons given for holding back, all in the same format. A consistent record makes differences between agencies visible at a glance.", "Items where assessments diverge sharply are the most valuable clues. Checking why evaluations split, in your next meeting, feeds directly into revising how you present your record or which market you target."]}, {"ja": ["有名企業での経験や肩書きだけを前面に出すと、実力の証拠は弱くなります。どの課題で、どんな判断をし、どんな結果につなげたかを示します。", "肩書きは入口にとどめ、意思決定の範囲や調整の難しさまで語ることで、再現できる力として伝わります。"], "en": ["Leading only with a famous employer name or an impressive title leaves the evidence of your actual ability thin. Show the problem you faced, the decision you made, and the result that followed, in concrete terms.", "Treat pedigree as an opening detail only. Describing your decision scope and the difficulty of aligning stakeholders presents your ability as reproducible in a different organisation, not borrowed from a brand."]}, {"ja": ["見送りの連絡は、落胆で終わらせず、記録する材料です。理由を経験不足、役割の不一致、報酬帯のずれなどに分類して残します。", "同じ理由が複数の会社で繰り返される場合は、伝え方や狙う役割の見直しが必要なサインです。一社だけの理由は在庫側の事情です。"], "en": ["A rejection message is material to record, not simply a disappointment to absorb. Classify each reason, such as insufficient experience, role mismatch, compensation gap, or timing, and keep it alongside the opportunity itself.", "When the same reason repeats across several agencies, it signals that your presentation or target role needs revision. A reason given by only one agency can more safely be read as that agency's inventory situation."]}, {"ja": ["エージェント経由だけに頼らず、直接応募など他の経路も並行して進めます。経路が増えるほど、一社の判断に左右されにくくなります。", "三十日から九十日の単位で、狙う役割、見せる実績、希望報酬、使う経路を見直します。反応で仮説を更新することが選択肢を広げます。"], "en": ["Run direct applications and other routes in parallel, rather than relying on agency channels alone. More routes mean your overall assessment is less likely to be determined by one agency's inventory or one recruiter's judgement.", "Review your target role, the evidence you lead with, your compensation expectations, and your channels every thirty to ninety days. Updating the hypothesis from actual responses is what steadily widens your real options."]}],
        "ja": "転職エージェントを『紹介件数』ではなく市場評価で比較する方法",
        "en": "How to Compare Career Agents by Market Signal, Not Introduction Volume",
        "ja_intro": "転職エージェントの価値を、送られてくる求人件数だけで測ると判断を誤ります。重要なのは、自分の経験がどの市場・役割・報酬帯で評価されているかを複数の経路から確かめることです。",
        "en_intro": "Counting introductions is a poor way to judge a career agency. The stronger question is how your experience is positioned across markets, role levels, and compensation bands, and whether that assessment is confirmed by more than one channel.",
        "sections": [("市場評価と求人在庫を分ける", "Separate market value from recruiter inventory"),("紹介ゼロを能力ゼロと解釈しない", "Do not equate zero introductions with zero capability"),("比較軸を5つに分解する", "Use five comparison dimensions"),("面談で評価根拠を聞く", "Ask for the basis of the evaluation"),("複数社の差分を記録する", "Record differences across agencies"),("ブランド依存を避ける", "Avoid pedigree-only signaling"),("見送り理由をデータ化する", "Turn rejection reasons into data"),("自力応募と併用する", "Run self-directed channels in parallel")],
    },
    "self-directed-job-search-system": {
        "ja": "人材紹介会社に依存しない、自力で仕事を取るキャリア探索システム",
        "en": "A Self-Directed Job Search System That Does Not Depend on Recruiters",
        "ja_intro": "紹介会社は有力なチャネルの一つですが、キャリアの入口を一社に握らせる必要はありません。直接応募、LinkedIn、知人紹介、専門コミュニティ、業務委託プラットフォームを組み合わせ、市場への接点を自分で増やします。",
        "en_intro": "Recruiters can be useful, but they should not control the entire entry point to your market. Direct applications, LinkedIn, referrals, specialist communities, and contract platforms can be combined into a repeatable search system.",
        "sections": [("探索チャネルを分散する", "Diversify search channels"),("応募ではなく仮説を管理する", "Manage hypotheses, not just applications"),("職務経歴書を役割別に変える", "Tailor evidence to the target role"),("実績をCase Card化する", "Turn experience into case cards"),("LinkedInを公開ポートフォリオにする", "Use LinkedIn as a public portfolio"),("週次で市場反応を測る", "Measure market response weekly"),("断られ方をデータ化する", "Turn rejection patterns into data"),("90日で探索戦略を更新する", "Reset the strategy every 90 days")],
    },
    "decision-rights-career-capital": {"section_copy":[{"ja": ["高い報酬は作業量だけでは決まりません。何を決め、何を捨て、どの不確実性を引き受けたかが値段を分けます。", "直近の仕事では、作業と自分の判断を分けて書き出します。その区別が、成果を別の職場でも説明できる実績に変えます。"], "en": ["High pay is rarely explained by the volume of tasks you completed. What matters more is what you were allowed to decide, what you chose not to do, and which uncertainties you personally owned.", "Start by separating assigned execution from your own judgment in recent work. Setting that baseline early turns a busy history into evidence another employer can understand, compare, and trust in a different professional setting or hiring conversation."]}, {"ja": ["金額だけでなく、誰の配置や優先順位まで動かせたかを確認します。権限が広いほど、任される仕事の難易度も上がります。", "面談では期待成果と評価方法に加えて、どこまで決められるかを聞きます。条件だけでなく、任される範囲まで比べて選びます。"], "en": ["Look beyond the size of a budget and ask whose assignments and priorities you could actually move in practice. Wider authority over money, people, and sequencing usually signals a harder, more valuable scope of work.", "In interviews, ask what outcome is expected, how success will be measured, and how far your authority extends. Compare roles on the scope you will own, not only on the compensation offered."]}, {"ja": ["うまくいった場面より、失敗時にどこまで責任を負ったかが問われます。説明を引き受けた範囲が、そのまま信頼の証拠になります。", "情報が足りない中で判断し、前提が崩れたときに立て直した経験は高く評価されます。回復の過程まで記録に残します。"], "en": ["Accountability becomes visible when something fails, not when everything goes smoothly. The range of consequences you had to explain and absorb is direct evidence of how much an organization trusted you.", "Senior work often rewards judgment made with incomplete information. Show how you decided, who you involved, and how you recovered when assumptions collapsed, rather than presenting only the final result alone."]}, {"ja": ["正解が見えない場面では、判断の理由と捨てた選択肢をその場で残します。記録の有無で、説得力は大きく変わります。", "証拠の最小単位は課題、判断、行動、結果、学びの5点です。データが少なくても、前後の状態と代理指標で事例として成立します。"], "en": ["When the right answer is unclear, record your reasoning and the options you rejected at the time, not weeks later. That contemporaneous note makes later explanations credible instead of reconstructed and vague.", "Use five fields as the minimum unit of evidence: problem, decision, action, result, and lesson. Even without perfect metrics, a clear before-and-after account with sensible proxy measures can stand as a solid case."]}, {"ja": ["会った回数自体には、ほとんど価値がありません。対立する論点を揃え、最終判断を引き出した経緯こそが実績になります。", "「会議を運営した」ではなく、何が決まり、何が進んだかまで語ります。調整を成果へつなげて示すことで、接点は証拠に変わります。"], "en": ["Simply meeting executives carries little value by itself. The evidence lies in aligning conflicting viewpoints, clarifying the real issue, and helping a final decision actually get made and acted on.", "Replace facilitated meetings with a decision narrative. Explain what was in conflict, who owned the final call, and what moved forward afterward, so communication is visibly connected to organizational progress."]}, {"ja": ["在籍年数や案件数では、判断の質は伝わりません。何を選び、何を見送り、どのリスクを引き受けたかを中心に語ります。", "予算や人員の制約、エスカレーションの基準、撤退の条件まで示すと、難易度と責任の重さが伝わります。"], "en": ["Years in a PM role and a count of projects do not convey the quality of your judgment. Lead instead with what you selected, what you deferred, and which risks you accepted.", "State the constraints of budget, time, and staffing, plus your escalation thresholds and exit criteria. That context shows difficulty honestly and proves you can limit losses while protecting the objective."]}, {"ja": ["自動化が進むほど、残る価値は判断と責任の引き受けに寄ります。曖昧な論点を決め、関係者を動かす力は代替されにくい部分です。", "案件が終わった直後に実績カードへ変換します。課題、役割、意思決定、結果、学びを1枚に残すことで、記憶に頼らず再利用できます。"], "en": ["As routine execution becomes more automated, durable value shifts toward judgment, accountability, and moving people around an ambiguous issue. Those are precisely the parts of decision ownership that resist simple automation.", "Convert each engagement into a one-page case card as soon as it ends. Capture the problem, your role, key decisions, results, and lessons for later reuse in a resume, interview, or proposal while details are fresh and still verifiable."]}, {"ja": ["応募先は、年収と並べて権限の範囲も条件にします。報酬が上がっても決める範囲が狭まれば、将来の市場価値は下がりかねません。", "1社の反応だけで自分の値を決めず、30日から90日で狙う役割と見せる実績を見直します。小さく試し、反応で仮説を更新し続けます。"], "en": ["In the next role, treat decision scope as a condition alongside salary. Higher pay with narrower authority can quietly reduce your future options, even when the immediate offer looks attractive at first glance.", "Do not let one company's response define your value. Review your target role and leading proof points every thirty to ninety days, test small changes, and update your positioning from real market feedback."]}],
        "ja": "年収を上げる人が積んでいる『意思決定権』というCareer Capital",
        "en": "Decision Rights as Career Capital: Why Ownership Raises Market Value",
        "ja_intro": "高い報酬につながる経験は、作業量の多さだけでは説明できません。何を決め、何に責任を持ち、どの不確実性を引き受けたか。意思決定権は経験を市場価値へ変換する重要なCareer Capitalです。",
        "en_intro": "High compensation is not explained by workload alone. What you were allowed to decide, what you were accountable for, and which uncertainties you owned often matter more than the number of tasks completed.",
        "sections": [("作業と意思決定を分ける", "Separate execution from decision ownership"),("予算・人・優先順位の権限を見る", "Map budget, people, and prioritization rights"),("失敗時の責任範囲を確認する", "Identify accountability when things fail"),("曖昧な状況での判断を残す", "Document decisions under ambiguity"),("経営層との接点を証拠化する", "Translate executive exposure into evidence"),("PM経験を年数ではなく判断で語る", "Describe PM work through decisions, not years"),("AI時代に残る価値を見る", "Focus on value that survives automation"),("次の職場では権限を条件にする", "Negotiate decision scope in the next role")],
    },
    "operations-improvement-case-study": {
        "ja": "業務改善を高単価案件につなげるCase Studyの作り方",
        "en": "How to Turn Operations Improvement Work into a High-Value Case Study",
        "ja_intro": "業務改善は、社内では評価されても外部市場では伝わりにくい経験です。『効率化しました』では弱く、何が詰まり、どう測り、何を変え、どの成果を出したかまで構造化して初めて持ち運べる実績になります。",
        "en_intro": "Operations improvement is often valuable inside a company but difficult to sell outside it. A portable case study needs the bottleneck, evidence, intervention, governance, stakeholder work, and measurable result.",
        "sections": [("改善前の構造を描く", "Describe the before-state"),("症状と原因を分ける", "Separate symptoms from causes"),("数字がない場合も測る", "Measure even when data is incomplete"),("関係者調整を成果として残す", "Capture stakeholder alignment"),("ツール導入を成果と混同しない", "Do not confuse tool implementation with improvement"),("リスクと制約を書く", "State risks and constraints"),("再現可能な方法論にする", "Turn work into a repeatable method"),("3分で話せるCaseにする", "Make the case explainable in three minutes")],
    },
    "freelance-to-employment-return-path": {
        "ja": "フリーランスから会社員へ戻れる人が先に作っている『戻り道』",
        "en": "Designing a Return Path from Freelance Work to Employment",
        "ja_intro": "独立は片道切符ではありません。問題は戻ることではなく、戻りたい時に選択肢が残っているかです。フリーランス期間を空白ではなく、成果・責任・顧客価値として説明できる設計が必要です。",
        "en_intro": "Freelancing does not have to be a one-way move. The real risk is discovering later that you failed to preserve options. Independent work should remain legible as outcomes, ownership, and client value rather than as a career gap.",
        "sections": [("独立前に撤退条件を決める", "Set exit conditions before going independent"),("顧客集中リスクを管理する", "Control client concentration"),("案件単価と年収を同一視しない", "Do not equate project rate with salary"),("会社員に伝わる実績形式を保つ", "Keep employment-legible evidence"),("肩書きより責任範囲を残す", "Preserve scope of responsibility"),("学習と営業を止めない", "Keep learning and business development active"),("再就職のタイミングを数値化する", "Use quantitative re-entry triggers"),("選択肢を持ったまま独立する", "Make independence increase optionality")],
    },
    "consulting-market-signal-matrix": {"section_copy":[{"ja": ["案件として買われるのは肩書きではなく、課題への判断と責任の範囲です。現状と目標と制約を分けて整理します。", "数字がない場合も、期間や関係者や対象部門の数で規模を示せます。固有名詞を伏せても、課題の構造と判断と結果は説明できます。"], "en": ["Buyers do not purchase a title; they purchase evidence that you can be trusted with a defined problem. Start by separating the current state, the target state, and the constraints, and decide in advance what would count as progress.", "Preserve scale even when headline metrics are unavailable, using duration, stakeholders, departments, or systems. Confidentiality still allows a strong case when you keep the problem structure, your decision, the trade-off, and the outcome."]}, {"ja": ["チームで出した結果の中で、自分の貢献がどこかを切り分けます。全体の実績を個人の成果に見せると、確認に耐えられなくなります。", "期待成果と意思決定権と評価方法を確認すると、任される範囲が見えてきます。積める経験まで含めて比較します。"], "en": ["A team result and your personal contribution are different signals, and mixing them weakens both. State what the engagement achieved, then isolate the decisions and actions that were actually yours.", "Before accepting work, ask what outcome is expected, what decision rights come with the role, and how success will be measured. Those answers reveal whether the buyer is purchasing execution capacity or genuine ownership."]}, {"ja": ["専門領域への理解は、用語の量ではなく、業界特有の制約の中で判断できる深さで伝わります。規制や商習慣が判断に与えた影響も示します。", "何を選び、何を捨て、どのリスクを引き受けたかを語ると、知識は判断力の証拠へ変わります。前提が崩れた際の立て直しも材料になります。"], "en": ["Domain depth is not vocabulary; it is judgment shaped by an industry's regulation, economics, customer structure, and operating constraints. Show how those specifics changed the options available and the decision you ultimately made.", "Explain what you chose, what you rejected, and which risks you accepted. Judgment under incomplete information, including how you recovered when assumptions failed, is often what separates senior expertise from general experience."]}, {"ja": ["人を動かした実績は、止まっていた物事が進んだ経緯で示します。対立した論点と揃えた情報と最終判断者を具体的に残します。", "成果額だけでなく、意思決定の速さやエラー削減も指標にできます。課題と判断と行動と結果と学びの五点で一枚にまとめます。"], "en": ["Execution leadership becomes credible when stalled work visibly moves. Record the disagreement, the information you assembled, the final decision owner, and what became possible once the decision was made.", "Use more than one headline metric: decision speed, error reduction, handoff quality, and recurrence prevention also show quality. A five-part case card covering problem, decision, action, result, and lesson makes that evidence reusable."]}, {"ja": ["役員層とのやり取りは、限られた時間で判断材料を揃え、決めるべきことを決めた経験として残します。誰に説明し、どの合意を得たかを示します。", "調整は補助作業ではなく、利害の異なる関係者の論点を揃える価値の高い仕事です。決定後に何が進んだかまでつなげます。"], "en": ["Executive communication should be captured as decision support, not polished reporting. Record who needed to decide, what information was missing, which concerns had to be aligned, and what agreement you secured.", "Replacing 'facilitated meetings' with a decision narrative changes the signal entirely. Stakeholder alignment across executives, operating teams, and vendors is valuable work when it is connected to movement and measurable outcomes."]}, {"ja": ["前提が固まらない案件で動けるかは、判断と回復の経緯で示します。成功の条件だけでなく、失敗の条件や制約も先に置きます。", "前提が崩れた際は、エスカレーションの基準と方針変更の判断を説明します。損失を抑えながら目的を守る姿勢が評価されます。"], "en": ["Ambiguity tolerance is visible in how you act before conditions are settled. State the failure conditions alongside the success conditions, including limits set by budget, time, staffing, regulation, contracts, and external dependencies.", "Also record escalation thresholds and exit criteria. Senior value lies not in forcing every plan through, but in changing course at the right moment while protecting the objective and limiting the downside."]}, {"ja": ["報酬の水準ごとに、求められる責任範囲と自律性と説明責任は変わります。帯が上がるほど、曖昧な課題への対応まで期待されます。", "帯に見合うかは、実績の規模だけでなく再現性と影響範囲で確認します。足りない要素は次の役割と証拠の作り方へ落とします。"], "en": ["Each rate band carries different expectations for scope, autonomy, and accountability for outcomes. As the band rises, buyers expect you to frame ambiguous problems and make decisions, not simply complete assigned analysis.", "Test your fit honestly against the band you target, using scale, complexity, influence, and repeatability. Where a signal is thin, define the next engagement and the evidence it needs to produce."]}, {"ja": ["市場の評価は一社の反応で決めず、複数の反応を並べて読みます。見せた実績と相手の反応と見送りの理由と報酬帯を記録します。", "反応が弱い場合は応募数を増やさず、見せる実績や狙う役割のうち一つだけを変えます。一定期間ごとに仮説を見直します。"], "en": ["Never let one company or one channel define your value, because inventory, timing, and client circumstances distort single reactions. Record the proof you led with, what buyers reacted to, rejection reasons, and discussed bands.", "Review the pattern every thirty to ninety days and change one variable at a time, such as proof point, target role, band, or channel. Iteration updates positioning with evidence instead of volume."]}],"ja":"コンサル案件で市場評価を見誤らないSignal Matrix","en":"A Signal Matrix for Reading Your Consulting Market Value","ja_intro":"コンサル案件では肩書きより、何を任せられると市場が判断しているかを分解する必要があります。","en_intro":"Consulting market value is easier to read when you separate the signals that buyers actually use to reduce hiring risk.","sections":[("案件化する経験を分ける","Separate experiences that convert into engagements"),("成果と役割を分ける","Separate outcome from role"),("業界知識の深さを見る","Measure domain depth"),("推進力を証拠化する","Evidence execution leadership"),("経営層対応を残す","Capture executive communication"),("曖昧さへの耐性を見る","Show ambiguity tolerance"),("報酬帯別に期待値を知る","Map expectations by rate band"),("市場反応で更新する","Update the matrix from market feedback")]},
    "portfolio-evidence-scorecard": {"ja":"職務経歴書より強いPortfolio Evidence Scorecardの作り方","en":"Build a Portfolio Evidence Scorecard Stronger Than a Resume","ja_intro":"経験を並べるだけでは、採用側は再現性を判断できません。証拠の強さを採点できる形にします。","en_intro":"A list of responsibilities is not enough for a buyer to judge repeatability. A scorecard makes the strength of your evidence visible.","sections":[("成果の客観性を見る","Measure outcome objectivity"),("意思決定を記録する","Record decision ownership"),("第三者証明を増やす","Add third-party validation"),("成果物を残す","Preserve artifacts"),("数字の質を確認する","Assess metric quality"),("守秘義務と両立する","Work within confidentiality"),("役割別に並び替える","Reorder evidence by target role"),("四半期ごとに更新する","Refresh the scorecard quarterly")]},
    "ai-assisted-career-research": {"section_copy":[{"ja": ["AIの回答は出発点にすぎず、企業の募集ページや公式資料など元の情報で裏付けを取ります。速さは便利ですが、正確さの代わりにはなりません。", "出典がたどれない情報は判断材料から外し、確認できた事実だけを調査の土台に置きます。元の文面まで戻る手間が、誤りの混入を防ぎます。"], "en": ["An AI answer is only a starting point, so trace every important claim back to the employer's own posting or official source material before you rely on it for any career decision. Speed never replaces verification.", "If a claim cannot be traced to a source you can inspect, set it aside rather than building on it, because untraceable information quietly becomes the foundation for confident but wrong conclusions. Verification starts at the source."]}, {"ja": ["何件の求人を見たのかを記録しなければ、市場の傾向なのか一部の募集なのかを区別できません。件数は結論の強さを決める材料になります。", "募集期間や職種、勤務地などの範囲も併せて残し、少ないサンプルで結論を急がないようにします。偏った母集団は偏った結論を生みます。"], "en": ["Record how many postings your view of the market actually rests on, because without a sample size you cannot tell a genuine market pattern from a handful of unusual advertisements. The count disciplines the conclusion.", "Note the period, role types, and locations covered as well, since a narrow or skewed sample will produce a narrow conclusion no matter how carefully the individual postings themselves were read. Coverage defines the claim's reach."]}, {"ja": ["実際に確認できた事実と、そこから読み取った解釈は分けて記録します。観測には日付と出典を添えます。", "両者を混ぜますと、根拠の弱い推測が検証済みの事実のように見えてしまいます。推測は推測として印を付けます。"], "en": ["Keep what you directly observed separate from what you inferred from it, attaching dates and sources to observations so their basis stays visible when you revisit the research later on. The distinction protects later reasoning.", "When observation and interpretation are mixed together, a weak guess starts to look like verified fact, and later decisions inherit that false confidence without anyone noticing where it came from."]}, {"ja": ["掲載日や募集状況を確認し、終了した求人や古い条件は分析から外します。鮮度の確認は調査の前提条件です。", "古い情報が残りますと、現在の需要や報酬水準を実際より大きくも小さくも誤認します。募集終了後の条件は現在の条件ではありません。"], "en": ["Check posting dates and whether each role is still open, and remove closed postings and outdated terms from your analysis before drawing any conclusions about current demand or pay levels. Currency matters as much as content.", "Stale evidence distorts in both directions, making demand look stronger or weaker than it is, so freshness is not a housekeeping detail but a precondition for trusting the whole picture."]}, {"ja": ["報酬額は、役割の範囲や勤務地、契約形態などの条件と切り離さずに読みます。同じ金額でも中身は大きく異なります。", "条件の異なる募集同士を単純に比べますと、金額の差が何によるものかを見誤ります。前提を揃えて初めて比較が成立します。"], "en": ["Read every compensation figure together with its conditions, including scope of responsibility, location, and employment type, because the same headline amount can describe very different jobs in practice. Conditions give figures their meaning.", "Comparing offers with different conditions as if they were equivalent hides what actually drives the difference in pay, and aligned assumptions are what make any comparison meaningful at all."]}, {"ja": ["一つの市場だけを見ますと、その市場固有の事情を全体の傾向と取り違えます。比較軸を揃えることが前提になります。", "職種や地域、企業規模の異なる市場を並べ、共通する動きと個別の事情を分けます。違いが見えることで仮説は磨かれます。"], "en": ["Looking at a single market invites you to mistake its local circumstances for a general trend, so compare markets using the same axes before deciding what the evidence really shows.", "Place different role types, regions, and company sizes side by side, and separate the movements they share from the circumstances that belong to one market alone and nowhere else. Comparison turns anecdotes into evidence."]}, {"ja": ["要約された内容は元の求人や資料と照合し、数字や条件の取り違えがないかを確認します。要約は便利でも原文ではありません。", "要約で省かれた前提や例外も見落としますと、判断そのものが静かにずれてしまいます。省略は要約の常であり、盲点にもなります。"], "en": ["Check AI summaries against the original postings and documents, looking specifically for numbers, conditions, or requirements that were altered, dropped, or softened somewhere between the source and the summary text.", "Summaries omit by design, and an omitted assumption or exception can shift a decision without announcing itself, which is why the original wording remains the reference point for verification."]}, {"ja": ["何を根拠に、どの選択肢を選び、何を見送ったのかを、その時点の情報とともに残します。記録は次の調査の起点にもなります。", "後から結果だけを見て判断を評価しますと、当時の妥当性まで誤って振り返ってしまいます。ログがあれば検証と修正が可能になります。"], "en": ["Record what evidence you relied on, which option you chose, and what you set aside, together with the information available at that moment, so the reasoning can be inspected later.", "Judging a past decision only by its outcome distorts the review, while a proper log lets you verify, correct, and improve the research process itself over successive search cycles."]}],"ja":"AIを使って転職市場を調べるときに外してはいけない検証手順","en":"A Verification Workflow for AI-Assisted Career Market Research","ja_intro":"AIは市場調査を速くしますが、求人の鮮度や報酬の根拠まで保証してくれるわけではありません。","en_intro":"AI can accelerate career research, but it does not guarantee freshness, coverage, or the validity of compensation claims.","sections":[("一次情報を起点にする","Start from primary sources"),("求人サンプル数を記録する","Record sample size"),("観測と解釈を分ける","Separate observation from interpretation"),("古い情報を除く","Remove stale evidence"),("報酬を条件付きで読む","Read compensation conditionally"),("複数市場を比較する","Compare multiple markets"),("AIの要約を検証する","Verify AI summaries"),("意思決定ログを残す","Keep a decision log")]},
    "high-value-pmo-deliverables": {"ja":"高単価PMOで評価される成果物と評価されない成果物","en":"PMO Deliverables That Signal High Value—and Those That Do Not","ja_intro":"PMOの価値は議事録や進捗表の量ではなく、意思決定と問題解決をどれだけ前へ進めたかで決まります。","en_intro":"PMO value is not the volume of minutes and trackers. It is the degree to which governance artifacts accelerate decisions and problem resolution.","sections":[("進捗表を意思決定につなげる","Connect status reporting to decisions"),("課題管理にオーナーを置く","Put owners on issues"),("リスクを早期に見せる","Expose risk early"),("会議体を減らす","Reduce unnecessary governance"),("経営報告を短くする","Make executive reporting concise"),("成果物の利用者を決める","Define the user of each artifact"),("エスカレーション基準を作る","Create escalation thresholds"),("PMOの成果を数字で残す","Quantify PMO outcomes")]},
    "salary-vs-career-capital-tradeoff": {"ja":"年収アップとCareer Capital、どちらを優先すべきか","en":"Salary Increase vs Career Capital: How to Evaluate the Trade-off","ja_intro":"次の仕事を年収だけで選ぶと、数年後の選択肢を減らすことがあります。報酬と将来の市場価値を同時に評価します。","en_intro":"Choosing the next role on salary alone can reduce future options. Compensation and portable career capital should be evaluated together.","sections":[("現在の報酬差を計算する","Calculate the immediate compensation gap"),("意思決定権を評価する","Value decision rights"),("希少経験を見る","Identify scarce experience"),("市場横断性を見る","Measure portability across markets"),("学習速度を見る","Assess learning velocity"),("ブランドの価値を分解する","Unbundle employer brand value"),("3年後の選択肢を置く","Model three-year options"),("撤退基準を決める","Set exit criteria")]},
    "direct-client-acquisition-playbook": {"section_copy":[{"ja": ["何でもできますではなく、誰のどの課題を解くのかを一文に絞ります。現状、期待値、制約を分けますと、判断しやすくなります。", "数字がない案件でも、対象人数、期間、部門数で規模は示せます。固有名詞は伏せながら、課題の構造と判断理由は残します。"], "en": ["Do not present yourself as able to do everything. State, in one sentence, whose specific problem you solve, and separate the current state, the expected outcome, and the constraints so clients can judge fit clearly.", "When financial figures are unavailable, show scale through headcount, duration, and departments involved. Withhold confidential names, but keep the problem structure and the reasoning behind your decisions concrete and inspectable for any reader."]}, {"ja": ["実績は経歴書ではなく、課題、判断、行動、結果、学びを一枚で公開します。短時間で再現可能性を確かめられる構成にします。", "一つの経路の反応だけで結論は出しません。相手の反応、見送りの理由、報酬帯まで記録しますと、次の提案をデータで決められます。"], "en": ["Publish proof as a one-page case card, not a long career history. Organise each case around the problem, your decision, the action, the result, and the lesson, so readers can assess reproducibility quickly.", "Never draw conclusions from the response of a single channel. Record what each prospect reacted to, why an opportunity stopped, and which compensation band was discussed, so the next move follows data rather than impressions."]}, {"ja": ["初回は売り込みではなく、期待成果、意思決定権、評価方法を確認する場にします。聞く順序と時間を決めますと、散らかりません。", "作業内容よりも、何を選び、何を捨て、どのリスクを引き受けたのかを語ります。情報が不十分でも判断し、立て直した経験ほど信頼につながります。"], "en": ["Treat the first meeting not as a sales pitch but as a structured check of expected outcomes, decision rights, and evaluation methods. Fix the order of questions and the time available in advance.", "Lead with decisions rather than tasks: what you chose, what you rejected, and which risks you accepted. Experience of judging with incomplete information and recovering when assumptions failed builds particular trust with senior buyers."]}, {"ja": ["提案の前に、課題がどこで詰まっているのかを切り分けます。成果額や工数だけでなく、意思決定の速さやエラー削減でも確認します。", "測りにくい仕事でも、改善前後の状態を文章で定義しますと事例になります。代理指標を置きますと、データが少なくても比較できます。"], "en": ["Before proposing anything, diagnose where the client's problem is actually stuck. Check not only revenue and effort, but also decision speed, error reduction, and whether the same problem keeps recurring over time.", "Even hard-to-measure work becomes a usable case when you define the before and after states in words. Proxy measures make comparison possible even when mature quantitative data is unavailable to either side."]}, {"ja": ["大きな契約から始めず、範囲と期間を区切った小さな仕事から始めます。関係者調整は、論点を揃えて決定を進める価値として示します。", "会議を運営したとは言わず、何が対立し、誰が最終判断者で、決定後に何が進んだのかを語ります。成果へ接続した説明が証拠になります。"], "en": ["Do not aim for a large contract at the outset. Start with a small engagement with a defined scope and period, and present stakeholder alignment as value that moves contested issues toward clear decisions.", "Never say only that you facilitated meetings. State what was in conflict, who the final decision maker was, and what moved forward after the decision, connecting communication directly to outcomes that matter."]}, {"ja": ["終わった仕事は、制約も含めて証拠に変えます。予算、時間、人員、契約の条件を示しますと、難易度と判断の質が伝わります。", "確認できる範囲だけを書き、誇張はしません。撤退や見直しの基準まで残しますと、損失を抑える力として評価されます。"], "en": ["Turn finished work into evidence, including its constraints. Showing budget, time, staffing, and contract conditions lets readers judge both the difficulty of the work and the quality of your judgment fairly.", "Write only what can be verified, and do not exaggerate. Recording escalation and exit criteria shows an ability to limit losses and protect the objective, rather than forcing every plan through regardless."]}, {"ja": ["紹介は偶然に任せず、案件終了直後に実績カードへ変換します。課題、役割、意思決定、実行、成果、学びをその場で残します。", "後から書くよりも具体性が高く、判断理由も失われません。整えた事例は、提案資料や面談、発信へ再利用できます。"], "en": ["Do not leave referrals to chance. Convert each engagement into a case card immediately after it ends, capturing the problem, your role, key decisions, execution, results, counterarguments, and lessons learned from it.", "Cases recorded immediately are more concrete, and the reasoning survives. A well-organised case can then be reused directly in proposals, client conversations, and professional profiles without rewriting the underlying evidence each time."]}, {"ja": ["値上げは希望額の宣言ではなく、相手のリスクを下げる証拠がそろえば進めます。三十日から九十日で、実績と希望報酬を見直します。", "反応が弱いときは量だけを増やさず、変える要素を一つに絞ります。小さく試す反復が、直接受注の土台になります。"], "en": ["A rate increase is not a declaration of a desired price. Raise rates in stages, once evidence that lowers the client's perceived risk is in place, reviewing proof and target compensation every thirty to ninety days.", "When response is weak, do not simply increase volume. Change one variable at a time, test small, and strengthen the evidence, because that disciplined repetition is the foundation of winning work directly."]}],"ja":"人材紹介会社を介さず直接案件を取るための実績設計","en":"An Evidence Playbook for Winning Direct Client Work","ja_intro":"直接案件では、仲介会社が代わりに作ってくれる信頼を自分で設計する必要があります。","en_intro":"Direct client work requires you to build the trust layer that an intermediary would otherwise provide.","sections":[("専門領域を狭く言う","Define a narrow problem space"),("Case Cardを公開する","Publish case cards"),("初回相談の型を作る","Structure the first consultation"),("課題を診断する","Diagnose before proposing"),("小さく受注する","Start with a small engagement"),("成果を証拠化する","Convert outcomes into proof"),("紹介が生まれる設計にする","Design for referrals"),("単価を段階的に上げる","Raise rates in stages")]},
    "midcareer-skill-obsolescence-audit": {"ja":"40代から始めるスキル陳腐化Audit","en":"A Mid-Career Skill Obsolescence Audit","ja_intro":"経験年数が増えるほど、強みと古くなった能力を分けて棚卸しする必要があります。","en_intro":"As experience accumulates, professionals need to distinguish durable strengths from skills that are becoming obsolete.","sections":[("作業スキルと判断スキルを分ける","Separate execution skills from judgment"),("市場需要を確認する","Check current market demand"),("AI代替リスクを見る","Assess AI exposure"),("業界固有知識を測る","Measure domain depth"),("学習コストを見積もる","Estimate reskilling cost"),("実務で補う","Use work to close gaps"),("証拠化できる学習を選ぶ","Choose learning that produces evidence"),("半年ごとに再監査する","Repeat the audit every six months")]},
    "project-rate-risk-adjustment": {"ja":"月100万円案件を年収1000万円と考えてはいけない理由","en":"Why a ¥1M Monthly Project Is Not the Same as a ¥10M Salary","ja_intro":"業務委託単価と会社員年収は構造が違います。稼働率、営業、空白期間、保険・税、集中リスクを含めて比較します。","en_intro":"Contract rates and employment salaries have different economics. Utilization, sales time, gaps, benefits, tax structure, and concentration risk all matter.","sections":[("稼働率を入れる","Model utilization"),("営業時間をコスト化する","Price business-development time"),("空白期間を置く","Include bench periods"),("福利厚生を換算する","Value benefits"),("入金サイトを見る","Model payment timing"),("顧客集中を測る","Measure client concentration"),("再契約確率を置く","Estimate renewal probability"),("撤退ラインを決める","Set a walk-away threshold")]},
    "executive-communication-career-signal": {"ja":"経営層への報告経験をCareer Capitalに変える方法","en":"Turn Executive Communication into Portable Career Capital","ja_intro":"経営層への報告は、資料作成ではなく、複雑な状況を意思決定可能な形に圧縮する仕事です。","en_intro":"Executive communication is not slide production. It is the work of compressing complexity into decision-ready information.","sections":[("論点を一文にする","State the issue in one sentence"),("選択肢を並べる","Frame alternatives"),("リスクを比較可能にする","Make risks comparable"),("推奨案を明確にする","Make the recommendation explicit"),("数字の前提を書く","State metric assumptions"),("反対意見を先に扱う","Address counterarguments early"),("決定事項を追跡する","Track decisions"),("実績として証拠化する","Convert communication into evidence")]},
    "career-optionality-portfolio": {"section_copy":[{"en": ["A single salary leaves your career exposed to one employer's decisions. Side work or contracting with a different structure means one ended engagement does not stop income, experience, and market contact together.", "Separate your current position, expectations, and constraints for each source, and decide in advance what change counts as progress. Without that baseline, even strong results are hard to explain in the next negotiation or application."], "ja": ["本業の給与だけに頼らず、副業や業務委託など異なる入口を持ちますと、一つの契約が止まっても収入の流れは止まりません。", "現状、期待値、制約を分け、各入口で何が変われば前進とみなすかを決めます。基準が曖昧ですと、説明が難しくなります。"]}, {"en": ["Turn each engagement into a one-page case card covering the problem, your decision, the action, the result, and the lesson. The same card can then serve a resume, an interview, a proposal, or a profile without rewriting.", "Remove confidential names, but keep scale, stakeholders, and trade-offs visible. Claims that stay within what you can verify build durable trust, while exaggerated stories collapse under follow-up questions in any market."], "ja": ["経験は、課題、判断、行動、結果、学びの5点で1枚にまとめますと、職務経歴書、面談、提案資料への転用が可能になります。", "守秘上、固有名詞は伏せながら、規模やトレードオフは残します。確認できる範囲だけを書く姿勢が、長期的な信頼につながります。"]}, {"en": ["Contacts concentrated in one company or one evaluator make a single reaction look like the whole market. Spread relationships across employers, recruiters, clients, and adjacent industries so no gatekeeper controls your next move.", "Record which proof each contact responded to, why opportunities stopped, and which compensation bands appeared. Patterns repeated across routes are strong signals; one rejection, however confident it sounds, is only one data point."], "ja": ["接点が一社や一人の評価者に寄りますと、その反応だけで市場を誤って判断しやすくなります。企業、紹介会社、顧客など経路を分けます。", "どの実績に相手が反応したか、見送り理由や報酬帯まで記録しますと、共通する反応を強いシグナルとして扱います。"]}, {"en": ["Before accepting outside work, check your employment rules, non-compete limits, confidentiality duties, and intellectual property terms. Work overlapping your employer's clients, data, or products should be declined, however attractive the fee looks.", "Make required disclosures early and keep files, devices, and working hours separate. Blurred boundaries let a small side engagement damage the trust your main role depends on, which is your most valuable asset."], "ja": ["始める前に就業規則、競業制限、守秘義務、知的財産の扱いを確認します。本業の顧客や情報と重なる案件は、条件が良くても避けます。", "必要な開示は先に行い、資料や端末も分けます。線引きを曖昧にしたまま進めますと、副業が本業の信用まで傷つけかねません。"]}, {"en": ["Set a weekly or monthly ceiling for outside work, and accept only what fits without weakening your main performance or health. Activity without a ceiling eventually returns as lower quality across everything you do.", "Compare recent activities on the same measures, then divide them into work to continue and work to stop. Allocate time by the experience and compensation gained, not by how busy each activity makes you feel."], "ja": ["週や月の時間に上限を置き、本業の成果と健康を守れる範囲でだけ引き受けます。上限がない活動は、質の低下として跳ね返ります。", "直近の経験を同じ軸で比べ、続ける活動と止める活動を分けます。忙しさではなく、得られる経験と報酬で配分を決めます。"]}, {"en": ["Before studying something new, name the engagement or role where you will use it. Learning linked to expected outcomes, decision rights, and evaluation methods is far more likely to convert into paid work.", "Test the skill on a small piece of work and record the response before committing further. Study alone leaves no evidence; a skill used on real work becomes proof the market can price."], "ja": ["学ぶ前に、それを使う案件や役割を想定します。期待成果、意思決定権、評価方法を確認できる学びほど、報酬へつながりやすくなります。", "小さく試し、反応を記録してから次を決めます。学習量だけを増やしても、案件で使った証拠がなければ市場は評価しにくいです。"]}, {"en": ["Agree the term, cancellation conditions, and exit criteria before an engagement starts. A design that lets you stop when assumptions collapse protects the objective while limiting the loss from any single commitment.", "Avoid depending on one client, product, or technology, and keep routes to the next option open. Document each case as soon as it ends, while decisions and results are still precise and usable."], "ja": ["契約期間、解約条件、撤退基準を始める前に決めます。前提が崩れたときに止められる設計が、損失を限定しながら目的を守ります。", "特定の顧客や技術へ寄せすぎず、移れる先を残します。案件終了直後に記録しますと、次の選択への活用が早くなります。"]}, {"en": ["Once a year, lay out income, evidence, contacts, and time allocation side by side and review them together. Fold in the results of smaller thirty-to-ninety-day tests, and replace assumptions the market has already outdated.", "When response is weak, change one variable, such as the proof you lead with or the role you target, rather than increasing volume. Repeated, recorded experiments are what steadily widen your real options."], "ja": ["年に一度、収入、実績、接点、時間配分を並べて見直します。30日から90日の検証結果も集め、古くなった前提を置き換えます。", "反応が弱いときは量を増やさず、見せる実績や狙う役割など変数を一つだけ変えます。繰り返す検証が選択肢を増やします。"]}],"ja":"転職・副業・業務委託を同時に持つCareer Optionalityの作り方","en":"Build Career Optionality Across Employment, Side Work, and Contracting","ja_intro":"キャリアの強さは一つの肩書きではなく、複数の収入・経験・接点へ移れる選択肢の数でも決まります。","en_intro":"Career strength is partly the number of credible options you can move between—not just the title you hold today.","sections":[("収入源を分ける","Diversify income sources"),("実績の用途を増やす","Make evidence reusable"),("ネットワークを分散する","Diversify network access"),("本業と副業の競合を避ける","Avoid conflicts between roles"),("時間の上限を決める","Set time limits"),("学習を案件に接続する","Connect learning to paid work"),("撤退可能性を保つ","Preserve reversibility"),("年1回ポートフォリオを組み替える","Rebalance the portfolio annually")]},
}

# Articles whose body copy is curated by hand for the short-form rewrite
# rollout (classification B). The automated body generators
# (polish_generated_articles.py, which replaces the first two paragraphs of
# every section with template variants, and expand_generated_articles.py,
# which inserts template depth paragraphs) must skip these article IDs in
# both locales so the curated copy is never overwritten. Any TOPICS article
# not listed here keeps the existing automated behaviour.
CURATED_REWRITE_ARTICLE_IDS = frozenset(
    {
        "ai-assisted-career-research",
        "career-agent-comparison-framework",
        "career-optionality-portfolio",
        "consulting-market-signal-matrix",
        "decision-rights-career-capital",
        "direct-client-acquisition-playbook",
        "executive-communication-career-signal",
        "freelance-to-employment-return-path",
        "high-value-pmo-deliverables",
        "midcareer-skill-obsolescence-audit",
        "operations-improvement-case-study",
        "portfolio-evidence-scorecard",
        "project-rate-risk-adjustment",
        "salary-vs-career-capital-tradeoff",
        "self-directed-job-search-system",
    }
)

PLANNED = [
    "consulting-market-signal-matrix",
    "portfolio-evidence-scorecard",
    "ai-assisted-career-research",
    "high-value-pmo-deliverables",
    "salary-vs-career-capital-tradeoff",
    "direct-client-acquisition-playbook",
    "midcareer-skill-obsolescence-audit",
    "project-rate-risk-adjustment",
    "executive-communication-career-signal",
    "career-optionality-portfolio",
]

JA_P1 = "この論点で最初に必要なのは、肩書きや自己評価ではなく、観測できる事実を分解することです。担当した仕事、判断した内容、関係者、制約、結果を並べると、経験のどこに市場価値があるかが見えてきます。『幅広く対応した』『頑張った』だけでは、外部の採用担当や発注者は再現性を判断できません。"
JA_P2 = "実務では証拠を一つにしないことが有効です。職務経歴書の一文、面談で話す具体例、第三者が確認できる成果物、数字や期間を同じ事実に結び付けます。守秘義務がある場合は固有名詞や機密数値を伏せ、課題の構造、自分の判断、トレードオフ、結果を中心に表現すれば、機密を守りながら実績を伝えられます。"
JA_P3 = "市場の反応は、能力だけでなく、求人在庫、タイミング、顧客事情、営業担当の得意領域、勤務地、契約形態にも左右されます。一つのチャネルの反応を自分の総合的な市場価値と混同せず、複数の経路で仮説を検証することが重要です。"
EN_P1 = "Start by separating observable facts from labels and self-assessment. List what you owned, what decisions you made, which stakeholders were involved, what constraints existed, and what changed. External buyers of talent cannot price vague statements such as 'supported the project' or 'handled a wide range of work.' They need evidence that helps them predict what you can repeat in a new environment."
EN_P2 = "Build more than one proof point around the same underlying fact. Connect a resume bullet, an interview story, a portfolio artifact, and a measurable boundary such as time, scale, or scope. Where confidentiality applies, remove names and sensitive figures but preserve the structure of the problem, the trade-off, the decision you owned, and the result. This makes the evidence consistent across recruiters, hiring managers, and clients."
EN_P3 = "Market response is shaped by capability, but also by inventory, timing, client preferences, geography, contract structure, and channel incentives. A weak response in one channel should trigger another test, not an immediate conclusion about your total market value. Use multiple channels and record the pattern of feedback."


def partner_block(locale: str, article_id: str) -> str:
    is_ja = locale == "ja"
    heading = "人材紹介サービスの選択肢を複数社で確認する" if is_ja else "Compare more than one career-support option"
    intro = "求人・支援対象・得意領域は各社で異なります。1社の回答だけを市場評価と考えず、現在の経験と希望に合う選択肢を比較してください。" if is_ja else "Coverage, role focus, and fit differ by provider. Compare options instead of treating one response as the whole market."
    disclosure = "※アフィリエイト広告です。登録前に各社の対象条件と最新情報をご確認ください。" if is_ja else "Advertisement / affiliate links. Confirm each provider's current eligibility and terms before registering."
    action = "選択肢を確認する" if is_ja else "Review this option"
    options = "".join(f'<section class="partner-option" data-partner-id="{pid}" data-offer-id="{offer}"><h3>{html.escape(name)}</h3><p class="partner-cta"><a href="{dest}" rel="nofollow" referrerpolicy="no-referrer-when-downgrade">{html.escape(name)}: {action}<img src="{track}" width="1" height="1" border="0" alt=""></a></p></section>' for pid, offer, name, dest, track in PARTNERS)
    return f'<aside class="partner-action partner-comparison" data-placement="{article_id}_{locale}_market_comparison"><div class="partner-label">Advertisement</div><h2>{heading}</h2><p>{intro}</p><div class="partner-options">{options}</div><p class="small">{disclosure}</p></aside>'


def body_html(topic: dict, locale: str) -> str:
    intro = topic[f"{locale}_intro"]
    parts = [f"<p>{html.escape(intro)}</p>"]
    section_copy = topic.get("section_copy")
    if section_copy is not None:
        if len(section_copy) != len(topic["sections"]):
            raise ValueError("Curated section count does not match the topic definition")
        for i, (ja, en) in enumerate(topic["sections"]):
            heading = ja if locale == "ja" else en
            paragraphs = section_copy[i].get(locale)
            if not isinstance(paragraphs, list) or len(paragraphs) < 2 or any(
                not isinstance(value, str) or not value.strip() for value in paragraphs
            ):
                raise ValueError(f"Missing curated {locale} paragraphs at section {i}: {heading}")
            parts.append(f"<h2>{html.escape(heading)}</h2>")
            parts.extend(f"<p>{html.escape(value)}</p>" for value in paragraphs)
    else:
        ja_lenses = [
            ("現状の記録", "まず直近の案件を時系列に並べ、着手前の状態と完了時の状態を区別します。関係者に説明できる成果だけを残し、自己評価と客観的な記録を混ぜないことが出発点です。"),
            ("判断の所在", "誰が方針を決め、誰が実行し、どの判断を自分が引き受けたかを整理します。単に会議へ参加した事実と、対立する選択肢から方針を選んだ実績は分けて記述します。"),
            ("数字の読み方", "売上や期間の数字だけを切り出さず、母数、比較対象、担当範囲を添えます。成果を誇張せず、変化が自分の行動にどこまで結び付くかを説明できるようにします。"),
            ("再現条件", "同じ成果が別の組織でも出せるとは限りません。予算、権限、チーム規模、意思決定速度のうち、結果を左右した条件を明示してから応用可能性を検討します。"),
            ("相手の評価軸", "採用側や発注側が解決したい課題を求人票と面談から抽出します。自分が話したい経験の羅列ではなく、相手の課題に対応する根拠を優先して提示します。"),
            ("小さな市場テスト", "一度の不採用や無回答を能力の結論にせず、応募先と提案内容を変えて反応を記録します。反応の差が生まれた要因を、条件と表現の両面から検証します。"),
            ("守秘と証拠", "顧客名や非公開数値は伏せても、課題の構造と自分の役割は説明できます。第三者に開示可能な成果物を選び、契約上の守秘義務を先に確認します。"),
            ("次の行動", "検討だけで終わらせず、今週実行する一つの改善と、結果を確認する日を決めます。反応が得られなければ前提を見直し、次の応募や商談に学びを反映します。"),
        ]
        en_lenses = [
            ("Baseline evidence", "Record the starting conditions and the observable end state of a recent assignment. Separate personal impressions from records a hiring manager or client could independently understand."),
            ("Decision ownership", "Identify who chose the direction, who executed it, and which trade-offs you personally owned. Attending a meeting is different from resolving a conflict between competing options."),
            ("Measurement context", "Attach a denominator, comparison period, and scope of responsibility to each number. A result without these boundaries can overstate the contribution of any single person."),
            ("Transfer conditions", "A result may depend on budget, authority, team size, or decision speed. State these dependencies before claiming that the same approach will work in a different organization."),
            ("Buyer requirements", "Extract the actual problem from a role description or client conversation. Present evidence that addresses that problem rather than listing every task you have performed."),
            ("Market experiment", "Treat a rejection or silence as one observation rather than a verdict. Vary the target role and evidence presented, then compare responses while recording what changed."),
            ("Confidentiality boundary", "Remove client identities and sensitive figures while retaining the problem structure and your specific contribution. Check contractual confidentiality duties before sharing artifacts."),
            ("Next measurable action", "Choose one change to test this week and a date to review the result. If the evidence does not improve the response, revise the assumption rather than repeating the same application."),
        ]
        for section_index, (ja, en) in enumerate(topic["sections"]):
            heading = ja if locale == "ja" else en
            if locale == "ja":
                lens, detail = ja_lenses[section_index % len(ja_lenses)]
                p1 = f"{heading}については、{topic['ja_intro']} {JA_P1} この節では特に「{lens}」を検討します。{detail}"
                p2 = f"{lens}を実行する際には、{heading}に関する自分の担当範囲、制約、関係者への説明を一枚の記録にまとめます。{detail} {JA_P2} {JA_P3}"
            else:
                lens, detail = en_lenses[section_index % len(en_lenses)]
                p1 = f"Consider {heading} in the context of {topic['en_intro']} {EN_P1} This section focuses specifically on {lens.lower()}. {detail}"
                p2 = f"To apply {lens.lower()} to {heading}, write down your own scope, constraints, and the evidence a prospective employer or client can check. {detail} {EN_P2} {EN_P3}"
            parts.extend([f"<h2>{html.escape(heading)}</h2>", f"<p>{html.escape(p1)}</p>", f"<p>{html.escape(p2)}</p>"])
    if locale == "ja":
        parts.extend([
            "<h2>根拠の扱い方</h2>",
            "<p>CareerRadarでは、公開資料が示す事実と、そこから導く解釈を分けます。WEFやOECDなどの調査は方向性を考える背景情報として扱い、個人の年収や成果を保証する根拠には使いません。</p>",
            "<h2>CareerRadarの実践チェック</h2>",
            "<p>次の応募や面談の前に確認する。①市場価値と求人在庫を分けているか。②成果・判断・再現性を説明できるか。③一つのチャネルで結論を出していないか。④見送り理由を記録しているか。⑤30日から90日で戦略を更新する仕組みがあるか。</p>",
        ])
    else:
        parts.extend([
            "<h2>Evidence and interpretation</h2>",
            "<p>CareerRadar separates source-supported facts from interpretation. Reports from bodies such as the WEF, OECD, and PMI are context for direction, not guarantees of individual pay or outcomes.</p>",
            "<h2>CareerRadar action check</h2>",
            "<p>Before your next application or interview: separate market value from one channel's inventory, be ready to explain outcomes and decisions, test more than one route, record rejection reasons, and set a 30- to 90-day review point.</p>",
        ])
    return "\n".join(parts)


def page(article_id: str, locale: str, published_at: str) -> str:
    topic = TOPICS[article_id]
    title = topic[locale]
    peer = "en" if locale == "ja" else "ja"
    peer_label = "Read in English" if locale == "ja" else "日本語で読む"
    desc = topic[f"{locale}_intro"][:160]
    return f'''<!doctype html>
<html lang="{locale}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="{html.escape(desc, quote=True)}">
  <title>{html.escape(title)} | CareerRadar</title>
  <link rel="canonical" href="{SITE_URL}/{locale}/articles/{article_id}.html">
  <link rel="alternate" hreflang="ja" href="{SITE_URL}/ja/articles/{article_id}.html">
  <link rel="alternate" hreflang="en" href="{SITE_URL}/en/articles/{article_id}.html">
  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/ja/articles/{article_id}.html">
  <link rel="stylesheet" href="../../assets/site.css">
</head>
<body>
<header class="site-header"><nav class="nav"><a class="brand" href="../../index.html">CareerRadar</a><div class="nav-links"><a href="../../review.html">Career Review</a><a href="../../index.html#insights">Insights</a><a href="{SITE_URL}/{peer}/articles/{article_id}.html">{peer_label}</a></div></nav></header>
<main><article class="article"><div class="eyebrow">Career Intelligence / {locale.upper()}</div><h1>{html.escape(title)}</h1><p class="article-meta">CareerRadar Editorial / {published_at.replace('-', '.')}</p>
{body_html(topic, locale)}
{partner_block(locale, article_id)}
<div class="actions"><a class="button primary" href="../../review.html">Career Review</a><a class="button secondary" href="{SITE_URL}/{peer}/articles/{article_id}.html">{peer_label}</a></div></article></main>
<footer class="footer"><div class="footer-inner"><div><strong>CareerRadar</strong><div class="small">Operated by HDN Co., Ltd.</div></div><div class="footer-links"><a href="../../privacy.html">Privacy</a><a href="../../terms.html">Terms</a><a href="../../disclosure.html">広告・アフィリエイト</a><a href="../../operator.html">運営者情報</a><a href="../../contact.html">お問い合わせ</a></div></div></footer>
</body></html>\n'''


def add_card(index: str, article_id: str) -> str:
    href = f"ja/articles/{article_id}.html"
    if f'href="{href}"' in index:
        return index
    topic = TOPICS[article_id]
    marker = '<section class="section" id="insights">'
    section = index.find(marker)
    grid = index.find('<div class="grid">', section)
    if section < 0 or grid < 0:
        raise ValueError("Homepage insights grid missing")
    insert_at = grid + len('<div class="grid">')
    summary = html.escape(topic['ja_intro'][:180])
    card = f'<a class="card" href="{href}"><span class="tag">New / JP + EN</span><h3>{html.escape(topic["ja"])}</h3><p>{summary}</p></a>'
    return index[:insert_at] + card + index[insert_at:]


def update_sitemap(xml: str, article_id: str, published_at: str) -> str:
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    xhtml = "http://www.w3.org/1999/xhtml"
    ET.register_namespace("", ns)
    ET.register_namespace("xhtml", xhtml)
    root = ET.fromstring(xml)
    existing = {n.find(f"{{{ns}}}loc").text for n in root if n.find(f"{{{ns}}}loc") is not None}
    for locale in ("ja", "en"):
        url = f"{SITE_URL}/{locale}/articles/{article_id}.html"
        if url in existing:
            continue
        node = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(node, f"{{{ns}}}loc").text = url
        ET.SubElement(node, f"{{{ns}}}lastmod").text = published_at
        for alt in ("ja", "en"):
            ET.SubElement(node, f"{{{xhtml}}}link", {"rel":"alternate","hreflang":alt,"href":f"{SITE_URL}/{alt}/articles/{article_id}.html"})
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def next_business_day(value: date) -> date:
    value += timedelta(days=1)
    while value.weekday() >= 5:
        value += timedelta(days=1)
    return value


def replenish(payload: dict, today: date) -> None:
    queue = payload.setdefault("release_queue", [])
    queued = [i for i in queue if i.get("status") == "queued"]
    known = {i["article_id"] for i in queue}
    cursor = max([today] + [date.fromisoformat(i["due_at"]) for i in queued])
    for article_id in PLANNED:
        if len([i for i in queue if i.get("status") == "queued"]) >= payload["target"]["publications_per_week"]:
            break
        if article_id in known:
            continue
        cursor = next_business_day(cursor)
        queue.append({"article_id": article_id, "due_at": cursor.isoformat(), "locales": ["ja", "en"], "status": "queued"})
        known.add(article_id)


def release_preflight(payload: dict, today: date) -> list[dict]:
    """Fail closed before any output is written, even for a later queued article."""
    due = []
    seen: set[str] = set()
    for item in payload.get("release_queue", []):
        if item.get("status") != "queued":
            continue
        article_id = item["article_id"]
        if article_id in seen:
            raise SystemExit(f"STOP: duplicate queued article ID: {article_id}")
        seen.add(article_id)
        locales = item.get("locales", ["ja", "en"])
        if (not isinstance(locales, list) or not locales
                or len(locales) != len(set(locales))
                or any(locale not in ("ja", "en") for locale in locales)):
            raise SystemExit(f"STOP: invalid queued locales: {article_id}")
        # Inspect BOTH language paths, including the language not listed in the queue.
        # A stale queued record must never overwrite an existing public artifact.
        for locale in ("ja", "en"):
            path = ROOT / locale / "articles" / f"{article_id}.html"
            if path.exists() or path.is_symlink():
                raise SystemExit(f"STOP: queued article has existing HTML; preserve {path.relative_to(ROOT)}")
        if date.fromisoformat(item["due_at"]) <= today:
            if article_id not in TOPICS:
                raise SystemExit(f"STOP: due article has no topic definition: {article_id}")
            due.append(item)
    return due


def main() -> int:
    today = date.today()
    payload = json.loads(CADENCE.read_text(encoding="utf-8"))
    due = release_preflight(payload, today)
    index = INDEX.read_text(encoding="utf-8")
    index = index.replace('href="ja/articles/brandless-high-income-path.html"<span', 'href="ja/articles/brandless-high-income-path.html"><span')
    sitemap = SITEMAP.read_text(encoding="utf-8")
    published = []
    rendered_pages: list[tuple[Path, str]] = []

    # Render every due page and build navigation metadata in memory first.
    # A failure in a later article must not leave earlier article files behind.
    for item in due:
        article_id = item["article_id"]
        published_at = today.isoformat()
        for locale in item.get("locales", ["ja", "en"]):
            path = ROOT / locale / "articles" / f"{article_id}.html"
            rendered_pages.append((path, page(article_id, locale, published_at)))
        index = add_card(index, article_id)
        sitemap = update_sitemap(sitemap, article_id, published_at)
        item["status"] = "published"
        item["published_at"] = published_at
        published.append(article_id)

    if published:
        payload["last_publication"] = {"article_id": published[-1], "published_at": today.isoformat(), "article_count": len(published), "locale_page_count": len(published) * 2}

    replenish(payload, today)
    # No filesystem writes occurred before the global check and full render.
    for path, content in rendered_pages:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    INDEX.write_text(index, encoding="utf-8")
    SITEMAP.write_text(sitemap, encoding="utf-8")
    CADENCE.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Editorial recovery complete. Published={len(published)}; queued={len([i for i in payload['release_queue'] if i.get('status') == 'queued'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

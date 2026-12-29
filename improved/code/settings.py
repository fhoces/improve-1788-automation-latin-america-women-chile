"""Every choice the paper leaves open, one switch each, with its place in the paper (see log/frozen.txt and out/choices.tsv)."""
# Task items of Table A1 (PIAAC column), grouped into the seven measures of section 3 (C3).
MEASURES = {
    "ict": "G_Q05E G_Q05G G_Q05D G_Q05A G_Q05C G_Q05F G_Q05H G_Q01B G_Q02A G_Q06".split(),
    "managerial": "F_Q04B F_Q03B F_Q02B F_Q02E F_Q04A".split(),
    "readiness": "I_Q04J I_Q04M I_Q04H I_Q04B I_Q04D I_Q04L".split(),
    "selforg": "D_Q11A D_Q11B D_Q11C D_Q11D".split(),
    "marketing": "G_Q01G G_Q03B G_Q03D F_Q02D".split(),
    "stem": "G_Q03F G_Q03G G_Q03H".split(),
    "physical": ["F_Q06B"],
}
S = dict(
    age_min=18, age_max=60,          # C1, section 3: "employed women and men aged 18-60"
    drop_isic=["A", "B"],            # C1, section 3 and Table 1 notes: agriculture, forestry, fishing; mining and quarrying
    isco_digits=3,                   # C2, section 4: SOC 6 digits to ISCO 3 digits (test T2 sets 1)
    link_rule="distinct_soc",        # C2: one duplicate per distinct SOC code in the group ("pairs": per ISCO4 x SOC, diagnostic D4)
    computer_skip=True,              # C4: valid skip of computer items = never (G_Q05x = 1, G_Q06 = 0)
    edu_cut=13,                      # C6, Table 2: low <= 13 years, high > 13
    age_groups=[(18, 25), (26, 40), (41, 60)],  # C6, Table 2
    glm_link="logit",                # C7: fractional binomial GLM (probit: diagnostic D3)
    fit_weight="SPFWT0",             # C7: survey weight x duplication weight (None: diagnostic D2)
    use_em=True,                     # C8: EM reweighting of Ibrahim (1990) (False: diagnostic D5, initial weights)
    tol=1e-8,                        # C8
    share_weight="SPFWT0",           # C10: Table 3 weighted within sex (None: diagnostic D1)
    cut=0.70,                        # C10: high risk
    by_sex=True,                     # section 4: separate fits for women and men (test T3 sets False)
    shuffle_seed=None,               # test T1
)

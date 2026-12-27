package main

import (
	"strings"
	"testing"
)

func TestMaterialStatementConservation(t *testing.T) {
	for input, want := range map[string]string{
		"2H2 + O2 → 2H2O":                          "2H₂ + O₂ → 2H₂O",
		"2Fe^3+ + 2I^- -> 2Fe^2+ + I2":             "2Fe³⁺ + 2I⁻ → 2Fe²⁺ + I₂",
		"CuSO4·5H2O -> CuSO4 + 5H2O":               "CuSO₄·5H₂O → CuSO₄ + 5H₂O",
		"Zn → Zn²⁺ + 2e⁻":                          "Zn → Zn²⁺ + 2e⁻",
		"NH₃·H₂O ⇌ NH₄⁺ + OH⁻":                     "NH₃·H₂O ⇌ NH₄⁺ + OH⁻",
		"Ag^+(aq) + Cl^-(aq) → AgCl(s)":            "Ag⁺(aq) + Cl⁻(aq) → AgCl(s)",
		"2Al + 2OH^- + 6H2O = 2[Al(OH)4]^- + 3H2↑": "2Al + 2OH⁻ + 6H₂O → 2[Al(OH)₄]⁻ + 3H₂↑",
		"2NO2(g) ⇌ N2O4(g)":                        "2NO₂(g) ⇌ N₂O₄(g)",
		"H2 + O2 = H2O":                            "!", "H2 -> H2": "!", "Ag^2+ + Cl^- -> AgCl": "!",
		"2H2 + O2 -> H4O": "!", "H0 + O = OH": "!", "e^- -> e^-": "!", "ab = Hg": "!",
		"Xx3 = Xx2 + Xx": "!", "0H2 + O -> H2O": "!", "[H -> H": "!", "→ H2": "!",
		"e^-(aq) + H^+ -> H": "!", "H2 + I2 = 2HI = H2 + I2": "!",
	} {
		v, e := validateStatement(ChemicalStatement{Equation: input, Condition: "核算"})
		if (e == nil && v.Display != want) || (e != nil && want != "!") {
			t.Errorf("%q => %s %v", input, v.Display, e)
		}
	}
	_, err := validateStatement(ChemicalStatement{Equation: "Fe^2+ -> Fe^3+"})
	if err == nil || !strings.Contains(err.Error(), "电荷") {
		t.Fatal("charge discrepancy", err)
	}
}

"""Mage: The Awakening 2E pass on the built sheet. Idempotent."""
import os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = "sheet-mg-ready"

ARCANA = ["death", "fate", "forces", "life", "matter", "mind", "prime", "space", "spirit", "time"]
PATHS = {
    "Acanthus": (["fate", "time"], "forces"),
    "Mastigos": (["mind", "space"], "matter"),
    "Moros": (["death", "matter"], "spirit"),
    "Obrimos": (["forces", "prime"], "death"),
    "Thyrsus": (["life", "spirit"], "mind"),
}
ORDERS = {
    "Adamantine Arrow": ["athletics", "intimidation", "medicine"],
    "Free Council": ["crafts", "persuasion", "science"],
    "Guardians of the Veil": ["investigation", "stealth", "subterfuge"],
    "Mysterium": ["investigation", "occult", "survival"],
    "Silver Ladder": ["expression", "persuasion", "subterfuge"],
    "Seers of the Throne": ["investigation", "occult", "persuasion"],
}
# Gnosis 1-10: ritual, trait max, yantras, paradox dice, combined, obsessions,
# mana max, mana/turn, highest arcanum, other arcanum
GNOSIS = [
    None,
    ("3 hours", 5, 2, 1, 1, 1, 10, 1, 3, 2),
    ("3 hours", 5, 2, 1, 1, 1, 11, 2, 3, 3),
    ("1 hour", 5, 3, 2, 2, 2, 12, 3, 4, 3),
    ("1 hour", 5, 3, 2, 2, 2, 13, 4, 4, 4),
    ("30 min", 5, 4, 3, 2, 2, 15, 5, 5, 4),
    ("30 min", 6, 4, 3, 3, 3, 20, 6, 5, 5),
    ("10 min", 7, 5, 4, 3, 3, 25, 7, 5, 5),
    ("10 min", 8, 5, 4, 3, 3, 30, 8, 5, 5),
    ("1 min", 9, 6, 5, 4, 4, 50, 10, 5, 5),
    ("1 min", 10, 6, 5, 4, 4, 75, 15, 5, 5),
]
MERITS = [
    "Adamant Hand", "Artifact", "Astral Adept", "Between the Ticks", "Cabal Theme",
    "Consilium Status", "Order Status", "Destiny", "Dream", "Egregore", "Enhanced Item",
    "Familiar", "Fast Spells", "Grimoire", "Hallow", "Imbued Item", "Infamous Mentor",
    "High Speech", "Lex Magica", "Mana Sensitivity", "Masque", "Mystery Cult Influence",
    "Occultation", "Potent Nimbus", "Potent Resonance", "Prelacy", "Sanctum", "Techne",
    "Shadow Name",
]
YANTRAS = [
    ("mg_y_tool", "Dedicated tool", 0),
    ("mg_y_path", "Path tool", 1),
    ("mg_y_order", "Order tool", 1),
    ("mg_y_speech", "High Speech", 2),
    ("mg_y_conc", "Concentration", 2),
    ("mg_y_runes", "Runes", 2),
    ("mg_y_demesne", "Demesne", 2),
    ("mg_y_env", "Environment", 1),
    ("mg_y_mudra", "Mudra", 1),
    ("mg_y_sym", "Sympathy", 1),
    ("mg_y_sac", "Sacrament", 1),
    ("mg_y_persona", "Persona", 1),
]

MAGE_CSS = """
.charsheet .sheet-mt-mage,.charsheet .sheet-mg-sel,.charsheet .sheet-mg-only{display:none}
.charsheet input.sheet-type[value=mage2]~* .sheet-mt-mage{display:inline-block}
.charsheet input.sheet-type[value=mage2]~* .sheet-mt-powers{display:none!important}
.charsheet input.sheet-type[value=mage2]~* input.sheet-wolf-generic[name=attr_Age],.charsheet input.sheet-type[value=mage2]~* input.sheet-wolf-generic[name=attr_Faction]{display:none}
.charsheet input.sheet-type[value=mage2]~* select.sheet-mg-sel{display:inline-block;max-width:140px}
.charsheet input.sheet-type[value=mage2]~* .sheet-mg-only{display:block}
.charsheet input.sheet-midtab[value=arcana]~.sheet-midpane.sheet-mp-arcana,.charsheet input.sheet-midtab[value=spells]~.sheet-midpane.sheet-mp-spells,.charsheet input.sheet-midtab[value=casting]~.sheet-midpane.sheet-mp-casting,.charsheet input.sheet-midtab[value=active]~.sheet-midpane.sheet-mp-active,.charsheet input.sheet-midtab[value=legacy]~.sheet-midpane.sheet-mp-legacy{display:block!important}
.charsheet input.sheet-midtab[value=arcana]~div:not(.sheet-midtabs):not(.sheet-midpane),.charsheet input.sheet-midtab[value=spells]~div:not(.sheet-midtabs):not(.sheet-midpane),.charsheet input.sheet-midtab[value=casting]~div:not(.sheet-midtabs):not(.sheet-midpane),.charsheet input.sheet-midtab[value=active]~div:not(.sheet-midtabs):not(.sheet-midpane),.charsheet input.sheet-midtab[value=legacy]~div:not(.sheet-midtabs):not(.sheet-midpane){display:none!important}
.charsheet input.sheet-midtab[value=arcana]+.sheet-midtabs button.sheet-mt-arcana,.charsheet input.sheet-midtab[value=spells]+.sheet-midtabs button.sheet-mt-spells,.charsheet input.sheet-midtab[value=casting]+.sheet-midtabs button.sheet-mt-casting,.charsheet input.sheet-midtab[value=active]+.sheet-midtabs button.sheet-mt-active,.charsheet input.sheet-midtab[value=legacy]+.sheet-midtabs button.sheet-mt-legacy{opacity:1;background-color:rgba(160,40,40,.28)!important;border-color:#b06a3a!important}
.charsheet .sheet-mg-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:4px 8px}
.charsheet .sheet-mg-row{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center;margin:2px 0}
.charsheet .sheet-mg-warn{color:#a01010;font-weight:700}
.charsheet .sheet-mg-ref{font-size:11px;line-height:1.35}
.charsheet input.sheet-type[value=mage2]~* fieldset.repeating_abilities{display:none}
"""


def dots(attr):
    bits = ['<input type="hidden" name="attr_%s" value="0" />' % attr,
            '<button type="action" class="sheet-dot sheet-zero" name="act_%s-0" title="Clear">&#215;</button>' % attr]
    for n in range(1, 6):
        bits.append('<button type="action" class="sheet-dot%s" name="act_%s-%d" title="%d"></button>' % (
            "" if n == 1 else " sheet-ne-" + " sheet-ne-".join(str(i) for i in range(1, n)), attr, n, n))
    return '<span class="sheet-dots">' + "".join(bits) + "</span>"


def opts(pairs, custom=True):
    out = ['<option value="">&#8212;</option>']
    for p in pairs:
        out.append('<option value="%s">%s</option>' % (p, p))
    if custom:
        out.append('<option value="Custom">Custom</option>')
    return "".join(out)


def arc_options():
    return "".join('<option value="arc_%s">%s</option>' % (a, a.title()) for a in ARCANA)


def spell_fields():
    return (
        '<label><span>Practice</span><input type="text" name="attr_practice" /></label>'
        '<label><span>Primary factor</span><select name="attr_primary"><option value="potency">Potency</option><option value="duration">Duration</option></select></label>'
        '<label><span>Withstand</span><input type="text" name="attr_withstand" /></label>'
        '<label><span>Casting</span><select name="attr_cast_as"><option value="improvised">Improvised</option><option value="praxis">Praxis</option><option value="rote">Rote</option></select></label>'
        '<label><span>Reach</span><input type="text" name="attr_reach" /></label>'
        '<label><span>Mana</span><input type="number" name="attr_mana_cost" value="0" /></label>'
        '<button type="action" class="sheet-quick" name="act_mg_load" title="Load into the Casting tab">Load into Caster</button>'
    )


def repeating(section, title, extra):
    return (
        '<div class="sheet-entry-section sheet-pw"><div class="sheet-entry-section-head"><span class="sheet-subheader">%s</span></div>'
        '<fieldset class="repeating_%s"><div class="sheet-entry">'
        '<input type="checkbox" class="sheet-entry-toggle sheet-entry-settings" name="attr_show" value="1" checked title="Show / hide entry settings" aria-label="Show / hide entry settings" />'
        '<div class="sheet-entry-head"><span class="sheet-set-gear">&#9881;</span>'
        '<button type="roll" class="sheet-entry-post" name="roll_post" title="Post to chat" value="&amp;{template:cofd-entry} {{charname=@{character_name}}} {{kind=%s}} {{name=@{name}}} {{f_short=@{short_desc}}} {{f_notes=@{notes}}}"><span class="sheet-entry-name" name="attr_name"></span></button>'
        '<input type="text" class="sheet-entry-short" name="attr_short_desc" placeholder="short description" />'
        '</div><div class="sheet-entry-body">'
        '<label class="sheet-wide"><span>Name</span><input type="text" name="attr_name" /></label>%s'
        '<label class="sheet-wide"><span>Notes</span><textarea name="attr_notes" rows="2"></textarea></label>'
        '</div></div></fieldset></div>'
    ) % (title, section, title, extra)


def toggle(name, label):
    return ('<label class="sheet-cfg-sw" title="%s"><input type="checkbox" name="attr_%s" value="1" />'
            '<span class="sheet-cfg-knob"></span><span>%s</span></label>') % (label, name, label)


def pane(key, inner):
    return '<div class="sheet-midpane sheet-mp-%s sheet-mg-only"><div class="sheet-leon-pane">%s</div></div>' % (key, inner)


def identity_html():
    return (
        '<div class="sheet-mg-only sheet-mg-id"><div class="sheet-mg-grid">'
        '<label>Shadow Name <input type="text" name="attr_mage_shadow" /></label>'
        '<label>Cabal <input type="text" name="attr_mage_cabal" /></label>'
        '<label>Path <select class="sheet-mg-sel" name="attr_mage_path">%s</select></label>'
        '<label>Order <select class="sheet-mg-sel" name="attr_mage_order">%s</select></label>'
        '<label>Aspiration 1 <input type="text" name="attr_mage_asp1" /></label>'
        '<label>Aspiration 2 <input type="text" name="attr_mage_asp2" /></label>'
        '<label>Aspiration 3 <input type="text" name="attr_mage_asp3" /></label>'
        '<label>Dedicated Tool <input type="text" name="attr_mage_tool" placeholder="Name" /></label>'
        '<label class="sheet-wide">Tool notes <input type="text" name="attr_mage_tool_notes" /></label>'
        '<label>Nimbus long-term <input type="text" name="attr_mage_nimbus_long" /></label>'
        '<label>Nimbus immediate <input type="text" name="attr_mage_nimbus_imm" /></label>'
        '<label>Nimbus tilt <input type="text" name="attr_mage_nimbus_tilt" /></label>'
        '<label>Signature <input type="text" name="attr_mage_nimbus_sig" /></label>'
        '</div><div class="sheet-mg-ref">Obsessions <span name="attr_mage_obs_count"></span> / <span name="attr_mage_obs_max"></span>'
        ' &#183; Mana per turn <span name="attr_mana_turn"></span>'
        ' &#183; Ruling <span name="attr_mage_ruling"></span> &#183; Inferior <span name="attr_mage_inferior"></span></div></div>'
    ) % (opts(PATHS), opts(list(ORDERS) + ["Nameless"]))


def arcana_pane():
    rows = []
    for a in ARCANA:
        rows.append(
            '<div class="sheet-mg-row"><b>%s</b>%s <span class="sheet-mg-ref" name="attr_arc_%s_tag"></span> '
            '<span class="sheet-mg-warn" name="attr_arc_%s_warn"></span></div>' % (a.title(), dots("arc_" + a), a, a)
        )
    armor = "".join('<option value="%s">%s Mage Armor</option>' % (a, a.title()) for a in ARCANA)
    return (
        '<div class="sheet-subheader">Arcana</div>' + "".join(rows) +
        '<label>Legacy ruling override <select name="attr_mage_legacy_arc"><option value="">None</option>' +
        "".join('<option value="%s">%s</option>' % (a, a.title()) for a in ARCANA) + '</select></label>'
        '<div class="sheet-mg-ref" name="attr_mage_gnosis_ref"></div>'
        '<div class="sheet-subheader">Attainments</div>'
        '<div class="sheet-mg-ref">Each Arcanum: 1 Mage Sight, 2 Mage Armor, Counterspell with the matching Arcanum. Mage Armor costs 1 Mana per scene.</div>'
        '<div class="sheet-mg-row">' + toggle("mage_armor_on", "Mage Armor active") +
        '<select name="attr_mage_armor">%s</select></div>' % armor +
        repeating("inured", "Inured Spells", '<label>Arcanum <input type="text" name="attr_arcanum" /></label>') +
        '<div class="sheet-mg-ref">Inured <span name="attr_mage_inured_count"></span> / Gnosis <span name="attr_mage_gnosis"></span></div>'
    )


def cast_pane():
    yan = "".join(toggle(k, "%s %+d" % (lab, n) if n else lab) for k, lab, n in YANTRAS)
    return (
        '<div class="sheet-subheader">Spellcasting</div><div class="sheet-mg-grid">'
        '<label>Arcanum <select name="attr_cast_arc">%s</select></label>'
        '<label>Spell level <input type="number" name="attr_cast_level" value="1" min="1" max="5" /></label>'
        '<label>Method <select name="attr_cast_method"><option value="improvised">Improvised</option><option value="praxis">Praxis</option><option value="rote">Rote</option></select></label>'
        '<label>Rote skill <select name="attr_cast_rote"><option value="">None</option>'
        '<option value="athletics">Athletics</option><option value="crafts">Crafts</option><option value="expression">Expression</option>'
        '<option value="intimidation">Intimidation</option><option value="investigation">Investigation</option><option value="medicine">Medicine</option>'
        '<option value="occult">Occult</option><option value="persuasion">Persuasion</option><option value="science">Science</option>'
        '<option value="stealth">Stealth</option><option value="subterfuge">Subterfuge</option><option value="survival">Survival</option></select></label>'
        '<label>Primary <select name="attr_cast_primary"><option value="potency">Potency</option><option value="duration">Duration</option></select></label>'
        '<label>Factor mode <select name="attr_cast_fmode"><option value="standard">Standard</option><option value="advanced">Advanced</option></select></label>'
        '<label>Potency steps <input type="number" name="attr_cast_pot" value="0" min="0" max="10" /></label>'
        '<label>Duration steps <input type="number" name="attr_cast_dur" value="0" min="0" max="10" /></label>'
        '<label>Scale steps <input type="number" name="attr_cast_scale" value="0" min="0" max="10" /></label>'
        '<label>Casting time <select name="attr_cast_time"><option value="ritual">Ritual</option><option value="instant">Instant</option></select></label>'
        '<label>Range <select name="attr_cast_range"><option value="touch">Touch / self</option><option value="sensory">Sensory</option></select></label>'
        '<label>Reach spent <input type="number" name="attr_cast_reach" value="0" min="0" max="10" /></label>'
        '<label>Mana spent <input type="number" name="attr_cast_mana" value="0" min="0" max="20" /></label>'
        '<label>Sleeper witnesses <input type="number" name="attr_cast_sleep" value="0" min="0" max="10" /></label>'
        '<label>Prior Paradox <input type="number" name="attr_cast_prior" value="0" min="0" max="20" /></label>'
        '</div>'
        '<div class="sheet-mg-row">%s %s</div>'
        '<div class="sheet-mg-ref" name="attr_cast_summary"></div>'
        '<div class="sheet-mg-row">'
        '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_cast" title="Roll Gnosis + Arcanum with the built pool">Cast</button>'
        '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_paradox" title="Roll Paradox">Paradox</button>'
        '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_release" title="Release Paradox">Release Paradox</button>'
        '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_contain" title="Contain Paradox with Wisdom">Contain Paradox</button>'
        '</div>'
        '<div class="sheet-subheader">Mage Sight and Nimbus</div><div class="sheet-mg-row">%s'
        '<span class="sheet-mg-ref">Active Sight is -2. Revelation is Gnosis + Arcanum - Opacity. Scrutiny is Gnosis + Arcanum.</span></div>'
        '<div class="sheet-mg-grid"><label>Opacity <input type="number" name="attr_sight_opacity" value="0" /></label></div>'
        '<div class="sheet-mg-row">'
        '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_reveal" title="Revelation">Revelation</button>'
        '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_scrutiny" title="Scrutiny">Scrutiny</button>'
        '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_flare" title="Nimbus Flare, Gnosis dice">Nimbus Flare</button>'
        '</div>'
    ) % ("".join('<option value="%s">%s</option>' % (a, a.title()) for a in ARCANA), yan,
         toggle("cast_roteq", "Rote quality"), toggle("mage_sight_on", "Mage Sight active"))


def legacy_pane():
    rows = []
    for n, g1, g2 in ((1, 2, 3), (2, 2, 3), (3, 4, 5), (4, 6, 7), (5, 8, 9)):
        rows.append('<label>Attainment %d (Gnosis %d / novel %d) <input type="text" name="attr_leg_att%d" /></label>' % (n, g1, g2, n))
    return (
        '<div class="sheet-subheader">Legacy</div><div class="sheet-mg-grid">'
        '<label>Legacy <input type="text" name="attr_leg_name" /></label>'
        '<label>Type <select name="attr_leg_kind"><option value="orthodox">Orthodox</option><option value="novel">Novel</option></select></label>'
        + "".join(rows) +
        '<label class="sheet-wide">Legacy yantras <input type="text" name="attr_leg_yantra" /></label>'
        '<label>Sanctum dots <input type="number" name="attr_sanctum" value="0" min="0" max="5" /></label>'
        '<label>Hallow <input type="text" name="attr_hallow" /></label>'
        '<label>Demesne <input type="text" name="attr_demesne" /></label>'
        '</div><div class="sheet-subheader">Familiar</div><div class="sheet-mg-grid">'
        '<label>Name <input type="text" name="attr_fam_name" /></label>'
        '<label>Power <input type="number" name="attr_fam_power" value="0" /></label>'
        '<label>Finesse <input type="number" name="attr_fam_finesse" value="0" /></label>'
        '<label>Resistance <input type="number" name="attr_fam_resist" value="0" /></label>'
        '<label class="sheet-wide">Notes <input type="text" name="attr_fam_notes" /></label>'
        '</div>' +
        repeating("cabal", "Cabal", '<label>Path <input type="text" name="attr_path" /></label><label>Order <input type="text" name="attr_order" /></label>')
    )


WORKER = r"""
        const MG_PATH = {Acanthus:[["fate","time"],"forces"], Mastigos:[["mind","space"],"matter"], Moros:[["death","matter"],"spirit"], Obrimos:[["forces","prime"],"death"], Thyrsus:[["life","spirit"],"mind"]};
        const MG_ORDER = {"Adamantine Arrow":["athletics","intimidation","medicine"], "Free Council":["crafts","persuasion","science"], "Guardians of the Veil":["investigation","stealth","subterfuge"], Mysterium:["investigation","occult","survival"], "Silver Ladder":["expression","persuasion","subterfuge"], "Seers of the Throne":["investigation","occult","persuasion"]};
        const MG_G = [null,["3 hours",5,2,1,1,1,10,1,3,2],["3 hours",5,2,1,1,1,11,2,3,3],["1 hour",5,3,2,2,2,12,3,4,3],["1 hour",5,3,2,2,2,13,4,4,4],["30 min",5,4,3,2,2,15,5,5,4],["30 min",6,4,3,3,3,20,6,5,5],["10 min",7,5,4,3,3,25,7,5,5],["10 min",8,5,4,3,3,30,8,5,5],["1 min",9,6,5,4,4,50,10,5,5],["1 min",10,6,5,4,4,75,15,5,5]];
        const MG_ARC = ["death","fate","forces","life","matter","mind","prime","space","spirit","time"];
        const MG_Y = {mg_y_path:1, mg_y_order:1, mg_y_speech:2, mg_y_conc:2, mg_y_runes:2, mg_y_demesne:2, mg_y_env:1, mg_y_mudra:1, mg_y_sym:1, mg_y_sac:1, mg_y_persona:1};
        ["arcana","spells","casting","active","legacy"].forEach(t => on("clicked:midtab_" + t, () => setAttrs({mid_tab: t})));
        MG_ARC.forEach(a => { for (let d = 0; d <= 5; d++) on("clicked:arc_" + a + "-" + d, () => setAttrs({["arc_" + a]: d})); });
        const mgNum = x => parseInt(x, 10) || 0;
        const mgSyncIds = () => getAttrs(["sheettype","Age","Faction","mage_path","mage_order","mage_path_custom","mage_order_custom"], v => {
            if (v.sheettype !== "mage2") return;
            const u = {};
            if (!v.mage_path && v.Age) u.mage_path = v.Age;
            if (!v.mage_order && v.Faction) u.mage_order = v.Faction;
            if (Object.keys(u).length) setAttrs(u, {silent: true});
        });
        const mgRefresh = () => getAttrs(["sheettype","potency","mage_path","mage_order","mage_legacy_arc","sanctum","cast_arc","cast_level","cast_method","cast_rote","cast_primary","cast_fmode","cast_pot","cast_dur","cast_scale","cast_time","cast_range","cast_reach","cast_mana","cast_sleep","cast_prior","cast_roteq","mage_tool","mage_sight_on","sight_opacity","morality"].concat(MG_ARC.map(a => "arc_" + a)).concat(Object.keys(MG_Y)).concat(["mg_y_tool"]), v => {
            if (v.sheettype !== "mage2") return;
            const g = Math.max(1, Math.min(10, mgNum(v.potency) || 1));
            const row = MG_G[g];
            const path = MG_PATH[v.mage_path] || null;
            const legacy = v.mage_legacy_arc || "";
            const u = {};
            u.mana_turn = String(row[7]);
            u.mage_gnosis = String(g);
            u.mage_obs_max = String(row[5]);
            u.mage_ruling = path ? path[0].join(", ") : "";
            u.mage_inferior = path ? path[1] : "";
            u.mage_gnosis_ref = "Gnosis " + g + ": ritual " + row[0] + ", trait max " + row[1] + ", yantras " + row[2] + ", Paradox " + row[3] + ", combined spells " + row[4] + ", obsessions " + row[5] + ", Mana " + row[6] + "/" + row[7] + ", highest Arcanum " + row[8] + ", other " + row[9] + ".";
            let hi = 0;
            MG_ARC.forEach(a => { hi = Math.max(hi, mgNum(v["arc_" + a])); });
            MG_ARC.forEach(a => {
                const dots = mgNum(v["arc_" + a]);
                let tag = "Common";
                if (legacy && a === legacy) tag = "Ruling";
                else if (path && path[0].indexOf(a) >= 0) tag = "Ruling";
                else if (path && path[1] === a) tag = "Inferior";
                u["arc_" + a + "_tag"] = tag;
                const cap = tag === "Inferior" ? 2 : (tag === "Ruling" ? 5 : 4);
                const gcap = dots === hi && hi > 0 ? row[8] : row[9];
                const over = dots > Math.min(cap, Math.max(gcap, tag === "Ruling" ? row[8] : row[9]));
                u["arc_" + a + "_warn"] = dots > cap ? "Over untrained max " + cap : (dots > (a === MG_ARC.slice().sort((x,y) => mgNum(v["arc_"+y]) - mgNum(v["arc_"+x]))[0] ? row[8] : row[9]) ? "Over Gnosis cap" : "");
                if (dots > cap) u["arc_" + a + "_warn"] = "Over " + tag + " max " + cap;
                else if (dots > row[8]) u["arc_" + a + "_warn"] = "Over Gnosis max " + row[8];
                else if (dots > row[9] && dots < hi) u["arc_" + a + "_warn"] = "Over other-Arcanum max " + row[9];
                else u["arc_" + a + "_warn"] = "";
            });
            const arc = v.cast_arc || "death";
            const dots = mgNum(v["arc_" + arc]);
            const level = Math.max(1, mgNum(v.cast_level) || 1);
            const rote = v.cast_method === "rote";
            const free = (rote ? 5 : dots) - level + 1;
            const reach = mgNum(v.cast_reach);
            const over = Math.max(0, reach - Math.max(0, free));
            const primaryFree = Math.max(0, dots - 1);
            const steps = Math.max(0, mgNum(v.cast_pot) - (v.cast_primary === "duration" ? 0 : primaryFree)) + Math.max(0, mgNum(v.cast_dur) - (v.cast_primary === "duration" ? primaryFree : 0)) + mgNum(v.cast_scale);
            let factor = -2 * steps;
            if (v.cast_time === "instant") factor -= 2;
            if (v.cast_range === "sensory") factor -= 2;
            let yan = 0, used = 0;
            Object.keys(MG_Y).forEach(k => { if (v[k] === "1") { yan += MG_Y[k]; used++; } });
            if (v.mg_y_tool === "1") used++;
            const yanCap = row[2];
            if (used > yanCap) yan = Math.min(yan, 5);
            yan = Math.min(5, yan);
            let pool = g + dots + yan + factor;
            const orderSkills = MG_ORDER[v.mage_order] || [];
            if (v.cast_rote && orderSkills.indexOf(v.cast_rote) >= 0) pool += 1;
            if (v.cast_rote) pool += mgNum(v[v.cast_rote]);
            let paradox = over * row[3] + mgNum(v.cast_prior) + mgNum(v.cast_sleep) - (v.mage_tool ? 2 : 0) - mgNum(v.cast_mana);
            if (v.cast_method === "improvised" && path && path[0].indexOf(arc) < 0) { /* mana noted below */ }
            u.cast_pool = String(pool);
            u.cast_paradox = String(Math.max(0, paradox));
            u.cast_summary = "Pool " + pool + " (Gnosis " + g + " + " + arc + " " + dots + " + yantras " + yan + " + factors " + factor + "). Free Reach " + Math.max(0, free) + ", overreach " + over + ". Paradox dice " + Math.max(0, paradox) + ". Improvised Common/Inferior costs 1 Mana. Praxis exceptional at 3. Dedicated tool -2 Paradox.";
            setAttrs(u, {silent: true});
        });
        const mgRoll = (name, pool) => {
            pool = Math.max(0, mgNum(pool));
            const dice = pool > 0 ? "{{roll=[[{((" + pool + "+?{@{modifiermacro}|0})@{rolltype_eff}" : "{{roll=[[{1d10cf1}>10]]}}";
            const mac = "&{template:cofd-entry} {{charname=@{character_name}}} {{gl_@{game_line}=1}} {{splat=@{game_line}}} {{kind=Mage}} {{name=" + name + "}} {{f_pool=" + pool + " dice}} " + dice;
            rrRun(mac, false);
        };
        on("clicked:mg_cast", () => getAttrs(["cast_pool","cast_summary"], v => mgRoll("Spellcasting", v.cast_pool)));
        on("clicked:mg_paradox", () => getAttrs(["cast_paradox"], v => mgRoll("Paradox", v.cast_paradox)));
        on("clicked:mg_release", () => getAttrs(["cast_paradox"], v => mgRoll("Release Paradox", v.cast_paradox)));
        on("clicked:mg_contain", () => getAttrs(["morality"], v => mgRoll("Contain Paradox", v.morality)));
        on("clicked:mg_reveal", () => getAttrs(["potency","cast_arc","sight_opacity"].concat(MG_ARC.map(a => "arc_" + a)), v => mgRoll("Mage Sight Revelation", mgNum(v.potency) + mgNum(v["arc_" + (v.cast_arc || "death")]) - mgNum(v.sight_opacity))));
        on("clicked:mg_scrutiny", () => getAttrs(["potency","cast_arc"].concat(MG_ARC.map(a => "arc_" + a)), v => mgRoll("Mage Sight Scrutiny", mgNum(v.potency) + mgNum(v["arc_" + (v.cast_arc || "death")]))));
        on("clicked:mg_flare", () => getAttrs(["potency"], v => mgRoll("Nimbus Flare", v.potency)));
        on("clicked:mg_wisdom", () => getAttrs(["morality"], v => {
            const w = mgNum(v.morality);
            const dice = w >= 8 ? 5 : (w >= 4 ? 3 : 1);
            mgRoll("Wisdom Degeneration", dice);
        }));
        on("clicked:mg_jump_cast", () => setAttrs({mid_tab: "casting"}));
        const mgLoad = (sec, ev) => {
            const id = r85Id(ev, sec);
            const p = "repeating_" + sec + "_" + id + "_";
            getAttrs([p+"arcanum", p+"level", p+"rote_skill", p+"cast_as", p+"name"], v => {
                const arc = String(v[p+"arcanum"] || "").toLowerCase();
                const u = {mid_tab: "casting", cast_level: v[p+"level"] || "1", cast_method: v[p+"cast_as"] || (sec === "rotes" ? "rote" : (sec === "praxes" ? "praxis" : "improvised"))};
                if (MG_ARC.indexOf(arc) >= 0) u.cast_arc = arc;
                const sk = String(v[p+"rote_skill"] || "").toLowerCase();
                if (sk) u.cast_rote = sk;
                setAttrs(u);
            });
        };
        ["rotes","praxes","spells"].forEach(sec => on("clicked:repeating_" + sec + ":mg_load", ev => mgLoad(sec, ev)));
        on("change:mage_path", e => { if (e.sourceType !== "player") return; setAttrs({Age: e.newValue || ""}); });
        on("change:mage_order", e => {
            if (e.sourceType !== "player") return;
            const skills = MG_ORDER[e.newValue] || [];
            const u = {Faction: e.newValue || ""};
            skills.forEach(s => { u[s + "_mark"] = "1"; });
            setAttrs(u);
        });
        on("sheet:opened change:sheettype change:potency change:mage_path change:mage_order change:mage_legacy_arc change:sanctum change:cast_arc change:cast_level change:cast_method change:cast_rote change:cast_primary change:cast_pot change:cast_dur change:cast_scale change:cast_time change:cast_range change:cast_reach change:cast_mana change:cast_sleep change:cast_prior change:mage_tool " + MG_ARC.map(a => "change:arc_" + a).join(" ") + " " + Object.keys(MG_Y).map(k => "change:" + k).join(" ") + " change:mg_y_tool", () => { mgSyncIds(); mgRefresh(); });
        on("sheet:opened", () => getAttrs(["mage_arc_mig"].concat(MG_ARC.map(a => "arc_" + a)), gate => {
            if (gate.mage_arc_mig === "1") return;
            getSectionIDs("abilities", ids => {
                if (!ids.length) { setAttrs({mage_arc_mig: "1"}, {silent: true}); return; }
                getAttrs(ids.flatMap(id => ["repeating_abilities_" + id + "_ability_name", "repeating_abilities_" + id + "_ability"]), v => {
                    const u = {mage_arc_mig: "1"};
                    ids.forEach(id => {
                        const nm = String(v["repeating_abilities_" + id + "_ability_name"] || "").toLowerCase();
                        if (MG_ARC.indexOf(nm) < 0) return;
                        const cur = mgNum(gate["arc_" + nm]);
                        const got = mgNum(v["repeating_abilities_" + id + "_ability"]);
                        if (!cur && got) u["arc_" + nm] = got;
                    });
                    setAttrs(u, {silent: true});
                });
            });
        }));
        on("sheet:opened change:repeating_obsessions change:repeating_inured remove:repeating_obsessions remove:repeating_inured change:repeating_activespells remove:repeating_activespells change:sanctum change:potency", () => {
            getSectionIDs("obsessions", oid => getSectionIDs("inured", iid => getSectionIDs("activespells", aid => {
                getAttrs(aid.map(id => "repeating_activespells_" + id + "_relinquished").concat(["sanctum","potency"]), v => {
                    const used = aid.filter(id => v["repeating_activespells_" + id + "_relinquished"] !== "1").length;
                    const max = mgNum(v.potency) + mgNum(v.sanctum);
                    setAttrs({mage_obs_count: String(oid.length), mage_inured_count: String(iid.length), mage_active_count: used + " / " + max}, {silent: true});
                });
            })));
        });
"""


def apply(h, c):
    if MARK in h:
        return h, c
    h = h.replace('mage2:[10,11,12,13,15,20,25,30,50,75,75]', 'mage2:[10,10,11,12,13,15,20,25,30,50,75]', 1)
    h = h.replace('Show Attribute dots 6 to 10 (Mortal / Hunter)', 'Show Attribute dots 6 to 10 (Gnosis, Blood Potency, Primal Urge 6+)', 1)
    # header selects, keeping Age and Faction as the stored values
    h = h.replace('<input type="text" class="sheet-wolf-generic" name="attr_Age">',
                  '<input type="text" class="sheet-wolf-generic" name="attr_Age"><select class="sheet-mg-sel" name="attr_mage_path">' + opts(PATHS) + '</select>', 1)
    h = h.replace('<input type="text" class="sheet-wolf-generic" name="attr_Faction">',
                  '<input type="text" class="sheet-wolf-generic" name="attr_Faction"><select class="sheet-mg-sel" name="attr_mage_order">' + opts(list(ORDERS) + ["Nameless"]) + '</select>', 1)
    h = h.replace('data-i18n="mana"', 'data-i18n="mana"', 1)
    needle = '<span class="sheet-game-line sheet-mage" data-i18n="mana"'
    i = h.find(needle)
    if i >= 0:
        j = h.find("</span>", i)
        h = h[:j+7] + ' <span class="sheet-mg-only sheet-mg-ref">/ turn <span name="attr_mana_turn"></span></span>' + h[j+7:]
    anchor = '<div class="sheet-corporeal sheet-section-header" data-i18n="other-traits-u">OTHER TRAITS</div>'
    if anchor not in h:
        raise SystemExit("other traits anchor missing")
    h = h.replace(anchor, identity_html() + anchor, 1)
    # mage tabs
    tab_anchor = 'name="act_midtab_powers"'
    if h.count(tab_anchor) != 1:
        raise SystemExit("powers tab missing")
    tabs = (
        '<button type="action" class="sheet-midtab-btn sheet-mt-mage sheet-mt-arcana" name="act_midtab_arcana" title="Arcana">Arcana</button>'
        '<button type="action" class="sheet-midtab-btn sheet-mt-mage sheet-mt-spells" name="act_midtab_spells" title="Spells">Spells</button>'
        '<button type="action" class="sheet-midtab-btn sheet-mt-mage sheet-mt-casting" name="act_midtab_casting" title="Casting">Casting</button>'
        '<button type="action" class="sheet-midtab-btn sheet-mt-mage sheet-mt-active" name="act_midtab_active" title="Active Spells">Active Spells</button>'
        '<button type="action" class="sheet-midtab-btn sheet-mt-mage sheet-mt-legacy" name="act_midtab_legacy" title="Legacy and Cabal">Legacy</button>'
    )
    # insert mage tabs after the powers button close
    p = h.find("</button>", h.find(tab_anchor))
    h = h[:p+9] + tabs + h[p+9:]
    # move mage spell sections out of the powers pane
    start = h.find('<div class="sheet-game-line sheet-mage2"><div class="sheet-entry-section sheet-rotes')
    end = h.find('<div class="sheet-game-line sheet-promethean2">', start)
    if start < 0 or end < 0:
        raise SystemExit("mage spell block missing")
    block = h[start:end]
    h = h[:start] + h[end:]
    split = block.find('<div class="sheet-entry-section sheet-activespells">')
    spells = block[:split]
    active = block[split:]
    # extra spell fields and arcana pool options, load button
    spells = spells.replace('<label><span data-i18n="lbl-source">Source / page</span>', spell_fields() + '<label><span data-i18n="lbl-source">Source / page</span>')
    spells = spells.replace('<option value="" disabled>--- Other ---</option>', '<option value="" disabled>--- Arcana ---</option>' + arc_options() + '<option value="" disabled>--- Other ---</option>')
    active = active.replace('<label class="sheet-wide"><span data-i18n="lbl-notes">Notes</span>',
                            toggle("relinquished", "Relinquished") + '<label class="sheet-wide"><span data-i18n="lbl-notes">Notes</span>', 1)
    gear = repeating("mgitems", "Enchanted / Imbued / Artifact Items",
                     '<label>Type <select name="attr_itype"><option>Enchanted</option><option>Imbued</option><option>Artifact</option></select></label>'
                     '<label>Power / Spell <input type="text" name="attr_power" /></label>'
                     '<label>Dice pool <input type="text" name="attr_pool" /></label>'
                     '<label>Mana <input type="number" name="attr_mana_cost" value="0" /></label>')
    spells += repeating("spells", "Known / Improvised Spells",
                        '<label>Arcanum <input type="text" name="attr_arcanum" /></label><label>Level <input type="text" name="attr_level" /></label>' + spell_fields())
    spells += repeating("grimoires", "Grimoires", '<label>Spells <input type="text" name="attr_spells" /></label>')
    active = ('<div class="sheet-mg-ref">Active spells <span name="attr_mage_active_count"></span> (Gnosis + Sanctum; relinquished spells do not count)</div>'
              + active +
              '<div class="sheet-subheader">Paradox Conditions</div><div class="sheet-mg-ref">Megalomaniacal, Rampant, and Paradox Conditions. Mark them in Conditions.</div>')
    panes = (pane("arcana", arcana_pane()) + pane("spells", spells) + pane("casting", cast_pane())
             + pane("active", active) + pane("legacy", legacy_pane()))
    col = '<div class="sheet-columns">'
    ci = h.find(col, h.find('name="attr_mid_tab"'))
    if ci < 0:
        raise SystemExit("columns anchor missing")
    h = h[:ci] + panes + h[ci:]
    # gear list inside the gear pane so it follows the Gear tab
    gmark = '<div class="sheet-midpane sheet-mp-gear">'
    gi = h.find(gmark)
    if gi < 0:
        raise SystemExit("gear pane missing")
    h = h[:gi + len(gmark)] + '<div class="sheet-mg-only">' + gear + '</div>' + h[gi + len(gmark):]
    # quick actions
    q = '<div class="sheet-quick-actions sheet-game-line sheet-mage2 sheet-mg-only sheet-mg-row">'
    q += '<button type="action" class="sheet-quick" name="act_mg_jump_cast" title="Open the Casting tab">Cast Spell</button>'
    q += '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_paradox" title="Paradox">Paradox</button>'
    q += '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_reveal" title="Mage Sight">Mage Sight</button>'
    q += '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_wisdom" title="Wisdom degeneration">Wisdom</button>'
    q += '<button type="action" class="sheet-quick sheet-was-roll" name="act_mg_flare" title="Nimbus Flare">Nimbus Flare</button></div>'
    hq = '<div class="sheet-quick-actions sheet-game-line sheet-hunter2">'
    if hq not in h:
        raise SystemExit("quick actions anchor missing")
    h = h.replace(hq, q + hq, 1)
    # merits
    add = "".join('<option value="%s">' % m for m in MERITS)
    h = h.replace('<datalist id="merit-list">', '<datalist id="merit-list">' + add, 1)
    # conditions
    conds = (
        '<div class="sheet-cg-cell sheet-game-line sheet-mage2"><input type="checkbox" class="sheet-cg-toggle" name="attr_cond_megalomaniacal" value="1" title="Megalomaniacal" /><span class="sheet-cg-btn">Megalomaniacal</span></div>'
        '<div class="sheet-cg-cell sheet-game-line sheet-mage2"><input type="checkbox" class="sheet-cg-toggle" name="attr_cond_rampant" value="1" title="Rampant" /><span class="sheet-cg-btn">Rampant</span></div>'
        '<div class="sheet-cg-cell sheet-game-line sheet-mage2"><input type="checkbox" class="sheet-cg-toggle" name="attr_cond_paradox" value="1" title="Paradox Condition" /><span class="sheet-cg-btn">Paradox</span></div>'
    )
    h = h.replace('<div class="sheet-cg-grid">', '<div class="sheet-cg-grid">' + conds, 1)
    # worker
    close = h.rfind("</script>")
    # last script is not necessarily the worker; find worker close
    w = h.find('<script type="text/worker">')
    wend = h.find("</script>", w)
    h = h[:wend] + WORKER + "\n" + h[wend:]
    h = h.replace('<div class="sheet-background">', '<div class="sheet-background"><input type="hidden" class="' + MARK + '" name="attr_mage_sheet_ready" value="1" />', 1)
    if MARK not in c:
        c = c.rstrip() + "\n" + MAGE_CSS
    return h, c


def main():
    hp = os.path.join(R, "dist", "sheet.html")
    cp = os.path.join(R, "dist", "sheet.css")
    h = open(hp, encoding="utf-8").read()
    c = open(cp, encoding="utf-8").read()
    h, c = apply(h, c)
    if len(c) > 625000:
        raise SystemExit("css %s over cap" % len(c))
    if any(ord(ch) > 127 for ch in c):
        raise SystemExit("non-ascii css")
    open(hp, "w", encoding="utf-8").write(h)
    open(cp, "w", encoding="utf-8").write(c)
    print("html", len(h), "css", len(c))


if __name__ == "__main__":
    main()

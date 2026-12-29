from app.services.timeline_data import EVENTS, ERAS, get_global_timeline

def test_global_timeline_contains_biblical_and_church_history():
    timeline = get_global_timeline()
    assert len(timeline["eras"]) >= 10
    assert len(timeline["events"]) >= 30
    ids = {event["id"] for event in timeline["events"]}
    assert "jesus" in ids
    assert "nicaea" in ids
    assert "reformation" in ids
    assert "vatican-ii" in ids

def test_timeline_highlights_genesis_chapter_range():
    timeline = get_global_timeline("Gênesis 15:1-6")
    assert "patriarchs" in timeline["highlighted_event_ids"]
    assert "origens-genesis" not in timeline["highlighted_event_ids"]

def test_timeline_highlights_jesus_for_gospel_passage():
    timeline = get_global_timeline("João 1:1-18")
    assert "jesus" in timeline["highlighted_event_ids"]

def test_timeline_highlights_pauline_context():
    timeline = get_global_timeline("Romanos 8")
    assert "paul" in timeline["highlighted_event_ids"]

def test_timeline_does_not_invent_absolute_date_for_genesis_origins():
    event = next(item for item in EVENTS if item["id"] == "origens-genesis")
    assert event["year"] is None
    assert event["precision"] == "undated"

def test_disputed_exodus_date_is_explicitly_labelled():
    event = next(item for item in EVENTS if item["id"] == "exodus")
    assert event["precision"] == "approximate_disputed"
    assert "1446" in event["dating_explanation"] and "1260" in event["dating_explanation"]

def test_public_timeline_api_returns_global_history(client):
    response = client.get("/api/v1/timeline", params={"passage_label": "João 1"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["version"] == "4.0"
    assert "jesus" in payload["highlighted_event_ids"]
    assert any(event["id"] == "reformation" for event in payload["events"])
    assert any(span["id"] == "samuel" for span in payload["spans"])
    assert isinstance(payload["highlighted_span_ids"], list)


def test_timeline_highlights_joshua_entry_into_canaan():
    timeline = get_global_timeline("Josué 1–5")
    assert "joshua-entry-canaan" in timeline["highlighted_event_ids"]


def test_timeline_highlights_joshua_conquest():
    timeline = get_global_timeline("Josué 6–24")
    assert "conquest-canaan" in timeline["highlighted_event_ids"]


def test_exodus_event_explains_relative_chronology_of_moses():
    event = next(item for item in EVENTS if item["id"] == "exodus")
    steps = event["chronology_steps"]
    labels = [step["label"] for step in steps]
    assert "Moisés foge para Midiã" in labels
    assert "Moisés em Midiã" in labels
    assert "Jornada de Israel pelo deserto" in labels
    assert any("430 anos" in step["duration"] for step in steps)



def test_genesis_timeline_is_split_into_narrative_events():
    timeline = get_global_timeline("Gênesis 1")
    assert "origens-genesis" in timeline["highlighted_event_ids"]
    assert "fall" not in timeline["highlighted_event_ids"]
    genesis_events = {event["id"] for event in timeline["events"]}
    assert {"fall", "cain-abel", "noah-flood", "babel", "patriarchs", "isaac", "jacob", "joseph-egypt"} <= genesis_events


def test_timeline_highlights_jonah_and_his_eighth_century_context():
    by_jonah = get_global_timeline("Jonas 3")
    by_kings = get_global_timeline("2 Reis 14:25")
    assert "jonah-jeroboam-ii" in by_jonah["highlighted_event_ids"]
    assert "jonah-jeroboam-ii" in by_kings["highlighted_event_ids"]
    event = next(item for item in EVENTS if item["id"] == "jonah-jeroboam-ii")
    names = {figure["name"] for figure in event["historical_figures"]}
    assert {"Jeroboão II", "Jonas, filho de Amitai", "Amós", "Oseias"} <= names
    assert "não informa" in event["description"]


def test_timeline_version_and_chronological_sequence():
    timeline = get_global_timeline()
    assert timeline["version"] == "4.0"
    genesis_ids = [event["id"] for event in timeline["events"] if event["era_id"] == "origens"]
    patriarch_ids = [event["id"] for event in timeline["events"] if event["era_id"] == "patriarcas"]
    assert genesis_ids.index("origens-genesis") < genesis_ids.index("fall") < genesis_ids.index("noah-flood") < genesis_ids.index("babel")
    assert patriarch_ids.index("patriarchs") < patriarch_ids.index("isaac") < patriarch_ids.index("jacob") < patriarch_ids.index("joseph-egypt")



def test_timeline_connects_kings_chronicles_and_prophets_to_shared_periods():
    cases = {
        "1 Reis 18": "elijah-carmel",
        "Amós 1": "jonah-jeroboam-ii",
        "Oseias 1": "jonah-jeroboam-ii",
        "Oseias 10": "hosea-northern-kingdom",
        "Isaías 7": "ahaz-isaiah-crisis",
        "2 Crônicas 28": "ahaz-isaiah-crisis",
        "2 Crônicas 18": "ahab-death-ramoth",
        "2 Reis 19": "sennacherib-701",
        "Isaías 37": "sennacherib-701",
        "Miqueias 1": "hezekiah-isaiah-micah",
        "2 Crônicas 34": "josiah-jeremiah-zephaniah",
        "Jeremias 1": "josiah-jeremiah-zephaniah",
        "Sofonias 1": "josiah-jeremiah-zephaniah",
        "Ezequiel 1": "ezekiel-first-vision",
        "2 Crônicas 36": "jerusalem-586",
        "Ageu 1": "darius-haggai-zechariah",
        "Esdras 5": "darius-haggai-zechariah",
        "Zacarias 1": "darius-haggai-zechariah",
    }
    for passage, event_id in cases.items():
        timeline = get_global_timeline(passage)
        assert event_id in timeline["highlighted_event_ids"], passage


def test_shared_timeline_marks_synchronisms_and_limits():
    by_id = {event["id"]: event for event in EVENTS}
    hezekiah = by_id["hezekiah-isaiah-micah"]
    josiah = by_id["josiah-jeremiah-zephaniah"]
    persian = by_id["darius-haggai-zechariah"]
    assert "não significa" in hezekiah["description"]
    assert "décimo terceiro ano" in josiah["historical_context_note"]
    assert "datas internas explícitas" in persian["historical_context_note"]
    assert all(event.get("historical_figures") for event in (
        by_id["omri-ahab-elijah"], hezekiah, josiah,
        by_id["ezekiel-first-vision"], persian
    ))



def test_hosea_ministry_is_not_mistaken_for_the_fall_of_samaria_itself():
    timeline = get_global_timeline("Oseias 10")
    assert "hosea-northern-kingdom" in timeline["highlighted_event_ids"]
    assert "samaria" not in timeline["highlighted_event_ids"]



def test_parallel_timeline_layers_include_samuel_across_judges_and_monarchy():
    timeline = get_global_timeline("1 Samuel 16")
    spans = {item["id"]: item for item in timeline["spans"]}
    assert "judges" in timeline["highlighted_event_ids"] or "saul" in timeline["highlighted_event_ids"]
    assert spans["samuel"]["era_id"] == "juizes"
    assert spans["samuel"]["category"] == "prophets"
    assert spans["samuel"]["start_year"] < spans["saul"]["start_year"]
    assert spans["samuel"]["end_year"] == spans["saul"]["end_year"]
    assert any("1 Samuel 8–16" in ref for ref in spans["samuel"]["references"])


def test_jeremiah_parallel_span_crosses_multiple_judah_reigns():
    timeline = get_global_timeline("Jeremias 37")
    spans = {item["id"]: item for item in timeline["spans"]}
    jeremiah = spans["jeremiah"]
    assert jeremiah["start_year"] < spans["josiah"]["end_year"]
    assert jeremiah["end_year"] == spans["zedekiah"]["end_year"]
    assert {"jehoiakim", "jehoiachin", "zedekiah"} <= set(spans)
    assert "Jeremias 37–44" in jeremiah["references"]


def test_parallel_timeline_spans_have_valid_categories_and_chronological_ranges():
    timeline = get_global_timeline()
    allowed = {"rulers", "prophets", "empires", "other"}
    assert timeline["spans"]
    assert all(item["category"] in allowed for item in timeline["spans"])
    assert all((item.get("sequence_start") is not None and item.get("sequence_end") is not None and item["sequence_start"] <= item["sequence_end"]) or (item.get("start_year") is not None and item.get("end_year") is not None and item["start_year"] < item["end_year"]) for item in timeline["spans"])
    assert {"judge-cycles", "eli", "samuel", "saul", "david", "solomon", "jeremiah", "zephaniah", "ezekiel", "jonah", "michaiah"} <= {item["id"] for item in timeline["spans"]}



def test_timeline_highlights_people_and_reigns_from_passage_ranges():
    samuel = get_global_timeline("1 Samuel 16")
    jeremiah = get_global_timeline("Jeremias 37")
    assert {"samuel", "saul", "david"} <= set(samuel["highlighted_span_ids"])
    assert {"jeremiah", "zedekiah"} <= set(jeremiah["highlighted_span_ids"])
    assert any(item["era_id"] == "reinos" for item in jeremiah["spans"] if item["id"] in jeremiah["highlighted_span_ids"])



def test_jonah_span_is_a_reign_window_not_a_claim_about_ministry_duration():
    timeline = get_global_timeline("Jonas 3")
    spans = {item["id"]: item for item in timeline["spans"]}
    jonah = spans["jonah"]
    assert "jonah" in timeline["highlighted_span_ids"]
    assert "jonah-jeroboam-ii" in timeline["highlighted_event_ids"]
    assert "reconstrução contextual plausível" in jonah["note"]
    assert "não significa que seu ministério durou todo o reinado" in jonah["note"].casefold()


def test_graphical_timeline_separates_north_south_and_links_ahab_with_elijah():
    timeline = get_global_timeline("1 Reis 18")
    spans = {item["id"]: item for item in timeline["spans"]}
    assert {"ahab", "elijah"} <= set(spans)
    assert spans["ahab"]["kingdom"] == "north"
    assert spans["elijah"]["kingdom"] == "north"
    assert spans["ahab"]["category"] == "rulers"
    assert spans["elijah"]["category"] == "prophets"
    assert "1 Reis 16:29–22:40" in spans["ahab"]["references"]


def test_parallel_timeline_identifies_northern_and_southern_figures():
    timeline = get_global_timeline("Oseias 1")
    spans = {item["id"]: item for item in timeline["spans"]}
    assert spans["jeroboam-ii"]["kingdom"] == "north"
    assert spans["hosea"]["kingdom"] == "north"
    assert spans["uzziah"]["kingdom"] == "south"
    assert spans["isaiah"]["kingdom"] == "south"
    assert spans["jeremiah"]["kingdom"] == "south"


def test_prophets_are_grouped_by_ministry_region_not_origin_or_kingdom_affiliation():
    timeline = get_global_timeline("Amós 1")
    spans = {item["id"]: item for item in timeline["spans"]}
    assert spans["amos"]["kingdom"] == "north"
    assert spans["amos"]["ministry_region"] == "north"
    assert spans["amos"]["ministry_region"] != "south"
    assert spans["isaiah"]["ministry_region"] == "south"
    assert spans["micah"]["ministry_region"] == "both"
    assert spans["jonah"]["ministry_region"] == "foreign"
    assert spans["ezekiel"]["ministry_region"] == "exile"
    assert spans["elijah"]["ministry_region"] == "north"
    assert spans["jeremiah"]["ministry_region"] == "south"


def test_timeline_contains_the_complete_biblical_lineages_of_israel_and_judah():
    timeline = get_global_timeline()
    rulers = {item["id"]: item for item in timeline["spans"] if item["category"] == "rulers"}
    expected = {
        # Monarquia unida
        "saul", "david", "solomon",
        # Reino do Norte
        "jeroboam-i", "nadab", "baasha", "elah", "zimri", "tibni", "omri",
        "ahab", "ahaziah-israel", "joram-israel", "jehu", "jehoahaz-israel",
        "jehoash-israel", "jeroboam-ii", "zechariah-israel", "shallum",
        "menahem", "pekahiah", "pekah", "hoshea",
        # Reino do Sul
        "rehoboam", "abijah", "asa", "jehoshaphat", "jehoram-judah",
        "ahaziah-judah", "athaliah", "joash-judah", "amaziah", "uzziah",
        "jotham", "ahaz", "hezekiah", "manasseh", "amon", "josiah",
        "jehoahaz-judah", "jehoiakim", "jehoiachin", "zedekiah",
    }
    assert expected <= set(rulers)
    assert len([item for item in rulers.values() if item["kingdom"] == "north"]) == 20  # 19 reis e Tibni, pretendente rival
    assert len([item for item in rulers.values() if item["kingdom"] == "south"]) == 20
    assert len([item for item in rulers.values() if item["kingdom"] == "united"]) == 3
    assert rulers["tibni"]["precision"] == "approximate_disputed"
    assert "pretendente rival" in rulers["tibni"]["note"]
    assert "sete dias" in rulers["zimri"]["note"]
    assert "três meses" in rulers["jehoahaz-judah"]["note"]


def test_kings_are_highlighted_by_their_specific_biblical_chapters():
    first_kings = get_global_timeline("1 Reis 15")
    second_kings = get_global_timeline("2 Reis 15")
    first_ids = set(first_kings["highlighted_span_ids"])
    second_ids = set(second_kings["highlighted_span_ids"])
    assert {"nadab", "baasha", "asa", "abijah"} <= first_ids
    assert {"zechariah-israel", "shallum", "menahem", "pekahiah", "pekah"} <= second_ids
    assert "ahaziah-israel" in set(get_global_timeline("1 Reis 22")["highlighted_span_ids"])
    assert "ahaziah-judah" in set(get_global_timeline("2 Reis 8")["highlighted_span_ids"])


def test_judah_last_kings_and_exile_are_split_into_distinct_historical_events():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "josiah-death-megiddo", "jehoahaz-deposed",
        "carchemish-605", "judah-first-babylonian-subjugation",
        "jerusalem-597", "ezekiel-first-vision",
        "jerusalem-586", "gedaliah-assassination", "jehoiachin-released",
    }
    assert expected <= set(events)
    assert "Megido" in events["josiah-death-megiddo"]["title"]
    assert "Neco II" in events["jehoahaz-deposed"]["description"]
    assert "605/604 a.C." in events["judah-first-babylonian-subjugation"]["date_label"]
    assert "não devem ser apresentados com a mesma certeza" in events["judah-first-babylonian-subjugation"]["historical_context_note"]
    assert events["jerusalem-597"]["ranges"] == [["2 Reis", 24, 24], ["Ezequiel", 1, 1]]
    assert events["jerusalem-586"]["ranges"] == [
        ["2 Reis", 25, 25], ["2 Crônicas", 36, 36],
        ["Lamentações", 1, 5], ["Jeremias", 39, 39], ["Jeremias", 52, 52],
    ]
    assert "582/581 a.C." in events["gedaliah-assassination"]["historical_context_note"]
    assert "não o retorno imediato dos exilados nem a restauração do reino" in events["jehoiachin-released"]["historical_context_note"]


def test_judah_exile_markers_do_not_duplicate_the_specific_597_and_586_events():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    overview = events["ezekiel-first-vision"]
    assert overview["year"] == -593
    assert overview["title"] == "Ezequiel inicia suas visões entre os deportados"
    assert ["2 Reis", 24, 25] not in overview["ranges"]
    assert ["2 Crônicas", 36, 36] not in overview["ranges"]
    assert ["Ezequiel", 1, 1] in overview["ranges"]
    ids = [event["id"] for event in timeline["events"] if event["era_id"] == "reinos"]
    orders = [event["order"] for event in timeline["events"] if event["era_id"] == "reinos"]
    assert len(ids) == len(set(ids))
    assert len(orders) == len(set(orders))


def test_persian_period_includes_purim_community_reforms_and_external_context():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "darius-decree-temple", "purim-established", "gerizim-sanctuary",
        "torah-reading-covenant", "nehemiah-reforms", "malachi-ministry",
        "elephantine-temple-letter",
    }
    assert expected <= set(events)
    assert events["darius-decree-temple"]["ranges"] == [["Esdras", 5, 6]]
    assert events["purim-established"]["ranges"] == [["Ester", 3, 3], ["Ester", 8, 9]]
    assert events["purim-established"]["year"] == -474
    assert events["torah-reading-covenant"]["ranges"] == [["Neemias", 8, 10]]
    assert events["nehemiah-reforms"]["ranges"] == [["Neemias", 13, 13]]
    assert events["malachi-ministry"]["precision"] == "approximate_disputed"
    assert events["gerizim-sanctuary"]["ranges"] == []
    assert "não um episódio narrado diretamente na Bíblia" in events["gerizim-sanctuary"]["description"]
    assert events["elephantine-temple-letter"]["year"] == -407
    assert events["elephantine-temple-letter"]["ranges"] == []
    assert all(events[event_id]["sources"] for event_id in expected)
    persian = [event for event in timeline["events"] if event["era_id"] == "persa"]
    assert len({event["id"] for event in persian}) == len(persian)
    assert len({event["order"] for event in persian}) == len(persian)


def test_persian_events_highlight_biblical_passages_and_disclose_ezra_chronology():
    assert "purim-established" in get_global_timeline("Ester 9")["highlighted_event_ids"]
    assert "torah-reading-covenant" in get_global_timeline("Neemias 8")["highlighted_event_ids"]
    assert "nehemiah-reforms" in get_global_timeline("Neemias 13")["highlighted_event_ids"]
    assert "malachi-ministry" in get_global_timeline("Malaquias 3")["highlighted_event_ids"]
    events = {event["id"]: event for event in get_global_timeline()["events"]}
    assert "398 a.C." in events["ezra-nehemiah"]["description"]
    assert "458 a.C." in events["ezra-nehemiah"]["description"]


def test_persian_restoration_period_has_distinct_return_temple_esther_and_nehemiah_events():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "cyrus", "return", "darius-haggai-zechariah",
        "second-temple-completed", "esther-persian-court",
        "ezra-nehemiah", "nehemiah-wall",
    }
    assert expected <= set(events)
    assert events["return"]["ranges"] == [["Esdras", 1, 3], ["2 Crônicas", 36, 36]]
    assert events["darius-haggai-zechariah"]["ranges"] == [
        ["Ageu", 1, 2], ["Zacarias", 1, 8], ["Esdras", 5, 5]
    ]
    assert events["second-temple-completed"]["ranges"] == [["Esdras", 6, 6]]
    assert "Assuero" in events["esther-persian-court"]["title"]
    assert "geralmente identificado com Xerxes I" in events["esther-persian-court"]["description"]
    assert events["ezra-nehemiah"]["ranges"] == [["Esdras", 7, 10]]
    assert events["nehemiah-wall"]["ranges"] == [["Neemias", 1, 6]]
    persian = [event for event in timeline["events"] if event["era_id"] == "persa"]
    ids = [event["id"] for event in persian]
    orders = [event["order"] for event in persian]
    assert len(ids) == len(set(ids))
    assert len(orders) == len(set(orders))


def test_assyrian_pressure_and_babylonian_transition_are_separate_timeline_events():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "menahem-assyrian-tribute", "tiglath-pileser-annexations",
        "samaria", "hezekiah-isaiah-micah", "sennacherib-701",
        "josiah-jeremiah-zephaniah", "carchemish-605",
        "jerusalem-597", "jerusalem-586",
    }
    assert expected <= set(events)
    assert "a data precisa e a relação" in events["menahem-assyrian-tribute"]["description"].casefold()
    assert "734–732 a.C." in events["tiglath-pileser-annexations"]["date_label"]
    assert "701 a.C." in events["sennacherib-701"]["date_label"]
    assert "relevos que representam a conquista de Laquis" in events["sennacherib-701"]["historical_context_note"]
    assert "605 a.C." in events["carchemish-605"]["date_label"]
    assert "não se deve harmonizar a diferença" in events["carchemish-605"]["historical_context_note"]
    assert events["hezekiah-isaiah-micah"]["ranges"] == [
        ["2 Reis", 18, 18], ["2 Reis", 20, 20], ["2 Crônicas", 29, 31],
        ["Isaías", 1, 1], ["Miqueias", 1, 1], ["Oseias", 1, 1],
    ]


def test_divided_monarchy_adds_distinct_events_from_rehoboam_to_athaliah():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "kingdom-split", "shishak-campaign", "omri-samaria", "elijah-carmel",
        "naboth-vineyard", "ahab-death-ramoth", "moab-revolt-mesha",
        "jehu-coup", "athaliah-joash",
    }
    assert expected <= set(events)
    assert events["kingdom-split"]["ranges"] == [["1 Reis", 12, 12], ["2 Crônicas", 10, 11]]
    assert "Karnak" in events["shishak-campaign"]["historical_context_note"]
    assert "não se deve desenhar uma rota militar precisa" in events["shishak-campaign"]["historical_context_note"]
    assert any("Mesha" in source or "Mesa" in source for source in events["omri-samaria"]["sources"])
    assert "não coincidem em todos os detalhes" in events["moab-revolt-mesha"]["description"]
    assert "1 Reis 22:1–40" in events["ahab-death-ramoth"]["references"]
    assert "2 Reis 9–10" in events["jehu-coup"]["references"]
    assert "2 Crônicas 22:10–23:21" in events["athaliah-joash"]["references"]


def test_divided_monarchy_event_markers_have_unique_order_and_precise_passage_ranges():
    timeline = get_global_timeline()
    events = [event for event in timeline["events"] if event["era_id"] == "reinos"]
    ids = [event["id"] for event in events]
    orders = [event["order"] for event in events]
    assert len(ids) == len(set(ids))
    assert len(orders) == len(set(orders))
    # The split marker no longer blankets every later chapter and duplicates all later events.
    split = next(event for event in events if event["id"] == "kingdom-split")
    assert split["ranges"] == [["1 Reis", 12, 12], ["2 Crônicas", 10, 11]]
    for event_id in ("shishak-campaign", "omri-samaria", "elijah-carmel", "naboth-vineyard", "ahab-death-ramoth", "moab-revolt-mesha", "jehu-coup", "athaliah-joash"):
        event = next(item for item in events if item["id"] == event_id)
        assert event["references"]
        assert event["ranges"]


def test_early_monarchy_timeline_covers_saul_david_and_solomon():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "saul-first-king", "saul-rejected-david-anointed", "david-goliath",
        "saul-pursues-david", "saul-death-gilboa", "david-kingdom-united",
        "david-jerusalem-ark", "davidic-covenant", "david-family-crisis",
        "david-final-years", "solomon-temple", "solomon-later-reign",
        "solomon-apostasy-division",
    }
    assert expected <= set(events)
    assert "1 Reis 6:1" in events["solomon-temple"]["historical_context_note"]
    assert "1 Reis 12" not in events["solomon-apostasy-division"]["references"]
    assert "calculado" in events["solomon-temple"]["date_label"]
    assert "c. 931/930 a.C." in events["solomon-apostasy-division"]["date_label"]
    assert "não uma data escrita no versículo" in events["solomon-temple"]["historical_context_note"]


def test_judges_timeline_covers_the_major_cycles_and_transition_to_samuel():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "judges-transition", "othniel-cycle", "ehud-shamgar", "deborah-barak",
        "gideon-abimelech", "tola-jair", "jephthah-ammon", "minor-judges",
        "samson-philistines", "judges-epilogue-dan", "judges-epilogue-gibeah",
        "ruth-judges-period", "eli-samuel-transition",
    }
    assert expected <= set(events)
    assert "Juízes 4–5" in events["deborah-barak"]["references"]
    assert any("1 Samuel 1–7" in ref for ref in events["eli-samuel-transition"]["references"])
    assert any("Rute 1–4" in ref for ref in events["ruth-judges-period"]["references"])
    assert "não identifica qual juiz" in events["ruth-judges-period"]["historical_context_note"]


def test_judges_timeline_discloses_regional_overlap_and_nonchronological_epilogue():
    timeline = get_global_timeline()
    note = timeline["dating_note"]
    events = {event["id"]: event for event in timeline["events"]}
    assert "sobreposições regionais" in note
    assert "não devem ser somados como uma sucessão nacional simples" in note
    assert "não precisa ter ocorrido depois de Sansão" in events["judges-epilogue-dan"]["description"]
    assert "Fineias" in events["judges-epilogue-gibeah"]["description"]
    assert "não é uma datação conclusiva" in note


def test_timeline_documents_the_specific_thiele_coregencies_without_extra_ruler_entries():
    timeline = get_global_timeline()
    spans = {item["id"]: item for item in timeline["spans"]}
    note = timeline["dating_note"]
    assert "c. 793–782 a.C." in spans["jehoash-israel"]["note"]
    assert "793" in spans["jeroboam-ii"]["note"] and "782" in spans["jeroboam-ii"]["note"]
    assert "c. 792–767 a.C." in spans["amaziah"]["note"]
    assert "792" in spans["uzziah"]["note"]
    assert "não chama esse caso de corregência formal" in note
    assert "sobreposição de Jeoás e Jeroboão II" in note
    assert "outras cronologias acadêmicas" in note


def test_timeline_expands_exodus_and_wilderness_events_without_absolute_years():
    timeline = get_global_timeline()
    ids = {event["id"] for event in timeline["events"]}
    expected = {
        "moses-return-egypt", "plagues-passover", "red-sea-crossing",
        "wilderness-provision", "sinai-covenant", "golden-calf",
        "tabernacle", "spies-kadesh", "balaam-moab", "moses-death",
    }
    assert expected <= ids
    for event in timeline["events"]:
        if event["id"] in expected - {"moses-return-egypt", "plagues-passover"}:
            assert event["year"] is None
            assert event["sequence_order"] is not None


def test_timeline_expands_exodus_and_joshua_events_in_narrative_order():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "moses-return-egypt", "plagues-passover", "red-sea-crossing",
        "wilderness-provision", "sinai-covenant", "golden-calf",
        "tabernacle", "spies-kadesh", "balaam-moab", "moses-death",
        "jericho-crossing", "jericho-fall", "joshua-southern-campaign",
        "joshua-northern-campaign", "tribal-allotments", "joshua-covenant-renewal",
    }
    assert expected <= set(events)
    assert events["moses-death"]["sequence_order"] < events["joshua-entry-canaan"]["sequence_order"]
    assert events["joshua-entry-canaan"]["sequence_order"] < events["jericho-crossing"]["sequence_order"]
    assert events["jericho-crossing"]["sequence_order"] < events["joshua-covenant-renewal"]["sequence_order"]
    for event_id in expected:
        assert events[event_id]["year"] is None
        assert events[event_id]["sequence_order"] is not None


def test_king_chronology_discloses_thiele_framework_and_overlapping_reigns():
    note = get_global_timeline()["dating_note"]
    assert "Edwin R. Thiele" in note
    assert "outras cronologias acadêmicas" in note
    assert "corregências" in note
    assert "barras anuais são apenas recursos gráficos" in note



def test_graphical_timeline_supports_narrative_sequence_without_absolute_dates():
    timeline = get_global_timeline()
    eras = {era["id"]: era for era in timeline["eras"]}
    assert eras["origens"]["axis_mode"] == "sequence"
    assert eras["egito"]["axis_mode"] == "sequence"
    assert eras["exodo"]["axis_mode"] == "sequence"
    for era_id in ("origens", "egito", "exodo"):
        events = [event for event in timeline["events"] if event["era_id"] == era_id]
        assert events
        assert all(event["year"] is None and event.get("sequence_order") is not None for event in events)


def test_graphical_timeline_has_figures_across_all_historical_eras():
    timeline = get_global_timeline()
    span_eras = {span["era_id"] for span in timeline["spans"]}
    assert {"origens", "patriarcas", "egito", "exodo", "juizes", "reinos", "persa", "helenistico", "romano", "igreja_antiga", "medieval", "reforma", "pos_reforma", "moderna", "contemporanea"} <= span_eras



def test_genesis_genealogies_calculate_lifespans_and_overlapping_generations():
    timeline = get_global_timeline("Gênesis 5")
    spans = {item["id"]: item for item in timeline["spans"]}
    assert "genealogy-chronology" in timeline["highlighted_event_ids"]
    assert {f"gen-{name}" for name in ("adam","seth","enos","kenan","mahalalel","jared","enoch","methuselah","lamech","noah")} <= set(spans)
    assert spans["gen-adam"]["start_year"] == 0
    assert spans["gen-seth"]["start_year"] == 130
    assert spans["gen-noah"]["start_year"] == 1056
    assert spans["gen-noah"]["end_year"] == 2006
    assert spans["gen-methuselah"]["end_year"] == 1656
    assert spans["gen-lamech"]["end_year"] == 1651
    assert spans["gen-enoch"]["end_kind"] == "translation"
    assert spans["gen-enoch"]["lifespan_years"] == 365


def test_genesis_11_genealogy_places_shem_and_abraham_with_textual_caveats():
    timeline = get_global_timeline("Gênesis 11")
    spans = {item["id"]: item for item in timeline["spans"]}
    assert "genealogy-chronology" in timeline["highlighted_event_ids"]
    assert spans["gen-shem"]["start_year"] == 1558
    assert spans["gen-arpachshad"]["start_year"] == 1658
    assert spans["gen-terah"]["start_year"] == 1878
    assert spans["gen-terah"]["end_year"] == 2083
    assert spans["gen-abraham"]["start_year"] == 2008
    assert spans["gen-abraham"]["end_year"] == 2183
    assert "Atos 7:4" in spans["gen-abraham"]["references"][0]
    assert "Leitura alternativa" in spans["gen-abraham"]["note"]


def test_relative_genealogy_timeline_shows_real_contemporaries_not_sequence_guesses():
    timeline = get_global_timeline("Gênesis 5")
    spans = {item["id"]: item for item in timeline["spans"]}
    # Matusalém e Noé estão vivos no ano relativo 1600; Adão já morreu.
    active_1600 = {item["id"] for item in spans.values() if item["era_id"] == "genealogias" and item["start_year"] <= 1600 <= item["end_year"]}
    assert {"gen-methuselah","gen-noah","gen-shem"} <= active_1600
    assert "gen-adam" not in active_1600
    # Na harmonização com Atos 7:4, Noé morre antes do nascimento de Abraão;
    # Sem e Éber, porém, são contemporâneos de Abraão.
    assert spans["gen-noah"]["end_year"] < spans["gen-abraham"]["start_year"]
    assert spans["gen-shem"]["start_year"] < spans["gen-abraham"]["start_year"] < spans["gen-shem"]["end_year"]
    assert spans["gen-eber"]["start_year"] < spans["gen-abraham"]["start_year"] < spans["gen-eber"]["end_year"]



def test_flood_is_marked_at_noahs_six_hundredth_year_in_relative_timeline():
    timeline = get_global_timeline("Gênesis 7")
    events = {item["id"]: item for item in timeline["events"]}
    spans = {item["id"]: item for item in timeline["spans"]}
    assert "genealogy-flood" in timeline["highlighted_event_ids"]
    assert spans["gen-noah"]["id"] in timeline["highlighted_span_ids"]
    assert events["genealogy-flood"]["year"] == 1656
    assert "600 anos" in events["genealogy-flood"]["title"]
    assert events["genealogy-methuselah-death"]["year"] == events["genealogy-flood"]["year"] == 1656
    assert "não afirma que Matusalém morreu nas águas" in events["genealogy-methuselah-death"]["description"]



def test_genealogy_method_discloses_textual_basis_and_assumptions():
    timeline = get_global_timeline()
    note = timeline["dating_note"]
    era = next(item for item in timeline["eras"] if item["id"] == "genealogias")
    assert "texto massorético" in note
    assert "genealogias telescopadas" in note
    assert "Septuaginta" in note
    assert "anos relativos" in era["description"]


def test_hellenistic_timeline_distinguishes_political_transitions_and_jewish_events():
    timeline = get_global_timeline()
    events = [event for event in timeline["events"] if event["era_id"] == "helenistico"]
    by_id = {event["id"]: event for event in events}
    expected = {
        "alexander", "alexander-levant", "diadochi", "ptolemaic-control",
        "septuagint-torah", "seleucid-control-judea", "antiochus-persecution",
        "maccabees", "temple-rededication", "hasmonean-independence",
    }
    assert expected <= set(by_id)
    orders = [event["order"] for event in events]
    assert len(orders) == len(set(orders))
    assert len(by_id) == len(events)
    assert by_id["septuagint-torah"]["year"] == -250
    assert "Pentateuco" in by_id["septuagint-torah"]["description"]
    assert "não" in by_id["septuagint-torah"]["description"]
    assert by_id["antiochus-persecution"]["precision"] == "approximate_disputed"
    assert "deuterocanônicos" in by_id["antiochus-persecution"]["description"]
    assert by_id["temple-rededication"]["year"] == -164
    assert "165/164" in by_id["temple-rededication"]["date_label"]
    assert by_id["hasmonean-independence"]["year"] == -142
    assert any("1 Macabeus 13:41–42" in ref for ref in by_id["hasmonean-independence"]["references"])


def test_hellenistic_events_are_highlighted_by_relevant_bible_passages():
    daniel = get_global_timeline("Daniel 11")
    assert "seleucid-control-judea" in daniel["highlighted_event_ids"]
    assert "antiochus-persecution" in daniel["highlighted_event_ids"]
    john = get_global_timeline("João 10:22")
    assert "temple-rededication" in john["highlighted_event_ids"]


def test_hasmonian_transition_events_cover_leadership_to_roman_client_king():
    timeline = get_global_timeline()
    events = [event for event in timeline["events"] if event["era_id"] in {"helenistico", "romano"}]
    by_id = {event["id"]: event for event in events}
    expected = {
        "jonathan-high-priest", "simon-assassination", "john-hyrcanus",
        "aristobulus-i", "alexander-jannaeus", "salome-alexandra",
        "hasmonean-civil-war", "pompey", "herod-becomes-king",
    }
    assert expected <= set(by_id)
    hellenistic = [event for event in events if event["era_id"] == "helenistico"]
    orders = [event["order"] for event in hellenistic]
    assert len(orders) == len(set(orders))
    assert by_id["jonathan-high-priest"]["year"] == -152
    assert any("1 Macabeus 10:18–21" in ref for ref in by_id["jonathan-high-priest"]["references"])
    assert by_id["simon-assassination"]["precision"] == "approximate_disputed"
    assert by_id["john-hyrcanus"]["year"] == -134
    assert by_id["aristobulus-i"]["year"] == -104
    assert by_id["alexander-jannaeus"]["year"] == -103
    assert by_id["salome-alexandra"]["year"] == -76
    assert by_id["hasmonean-civil-war"]["year"] == -67
    assert by_id["pompey"]["year"] == -63
    assert by_id["herod-becomes-king"]["year"] == -37


def test_hasmonian_and_herodian_events_are_highlighted_by_relevant_passages():
    timeline = get_global_timeline("Mateus 2")
    assert "herod-becomes-king" in timeline["highlighted_event_ids"]


def test_roman_judea_events_trace_herod_to_agrippa_i():
    timeline = get_global_timeline()
    events = [event for event in timeline["events"] if event["era_id"] == "romano"]
    by_id = {event["id"]: event for event in events}
    expected = {
        "herod-temple-expansion", "herod-death-partition",
        "archelaus-deposed-quirinius", "antipas-tiberias",
        "john-baptist-execution", "pilate-prefecture",
        "agrippa-first-rule", "jesus",
    }
    assert expected <= set(by_id)
    orders = [event["order"] for event in events]
    assert len(orders) == len(set(orders))
    assert by_id["herod-temple-expansion"]["year"] == -20
    assert by_id["herod-death-partition"]["year"] == -4
    assert by_id["archelaus-deposed-quirinius"]["year"] == 6
    assert "posterior" in by_id["archelaus-deposed-quirinius"]["description"]
    assert by_id["antipas-tiberias"]["year"] == 20
    assert by_id["john-baptist-execution"]["precision"] == "approximate_disputed"
    assert by_id["pilate-prefecture"]["year"] == 26
    assert "praefectus" in by_id["pilate-prefecture"]["description"]
    assert by_id["agrippa-first-rule"]["year"] == 41
    assert "Atos 12:1–23" in by_id["agrippa-first-rule"]["references"]


def test_roman_judea_events_highlight_gospel_and_acts_passages():
    luke = get_global_timeline("Lucas 3:1")
    assert "herod-death-partition" in luke["highlighted_event_ids"]
    assert "antipas-tiberias" in luke["highlighted_event_ids"]
    assert "pilate-prefecture" in luke["highlighted_event_ids"]
    acts = get_global_timeline("Atos 12")
    assert "agrippa-first-rule" in acts["highlighted_event_ids"]


def test_late_acts_and_roman_persecution_events_are_distinct():
    timeline = get_global_timeline()
    events = [event for event in timeline["events"] if event["era_id"] == "romano"]
    by_id = {event["id"]: event for event in events}
    expected = {
        "agrippa-ii-territories", "paul-caesarea-felix",
        "paul-hearing-festus-agrippa", "paul-voyage-malta",
        "paul-rome-house-arrest", "james-brother-jesus-execution",
        "rome-fire-neronian-persecution", "first-jewish-revolt",
        "temple-70",
    }
    assert expected <= set(by_id)
    orders = [event["order"] for event in events]
    assert len(orders) == len(set(orders))
    assert by_id["agrippa-ii-territories"]["year"] == 53
    assert by_id["paul-caesarea-felix"]["precision"] == "approximate_disputed"
    assert by_id["paul-hearing-festus-agrippa"]["year"] == 59
    assert by_id["paul-voyage-malta"]["year"] == 60
    assert by_id["paul-rome-house-arrest"]["year"] == 61
    assert "não narra" in by_id["paul-rome-house-arrest"]["description"]
    assert by_id["james-brother-jesus-execution"]["year"] == 62
    assert "não confundir" in by_id["james-brother-jesus-execution"]["description"].casefold()
    assert by_id["rome-fire-neronian-persecution"]["year"] == 64
    assert "em Roma" in by_id["rome-fire-neronian-persecution"]["description"]
    assert by_id["first-jewish-revolt"]["year"] == 66
    assert "70 d.C." in by_id["first-jewish-revolt"]["description"]


def test_late_acts_events_highlight_relevant_bible_ranges():
    acts = get_global_timeline("Atos 26")
    assert "paul-hearing-festus-agrippa" in acts["highlighted_event_ids"]
    acts27 = get_global_timeline("Atos 27")
    assert "paul-voyage-malta" in acts27["highlighted_event_ids"]
    acts28 = get_global_timeline("Atos 28")
    assert "paul-rome-house-arrest" in acts28["highlighted_event_ids"]
    mark = get_global_timeline("Marcos 13")
    assert "first-jewish-revolt" in mark["highlighted_event_ids"]


def test_early_hellenistic_judea_has_documentary_and_geopolitical_context():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {"zenon-papyri", "tobiad-family-ptolemaic", "raphia-battle"}
    assert expected <= set(events)
    assert all(events[event_id]["record_type"] == "historical_context" for event_id in expected)
    assert all(events[event_id]["ranges"] == [] for event_id in expected)
    assert events["zenon-papyri"]["year"] == -260
    assert events["tobiad-family-ptolemaic"]["precision"] == "approximate_disputed"
    assert events["raphia-battle"]["year"] == -217
    assert "Celessíria" in events["raphia-battle"]["description"]
    assert "não significa que a batalha tenha ocorrido na Judeia" in events["raphia-battle"]["historical_context_note"]
    assert all(events[event_id]["sources"] for event_id in expected)
    hellenistic = [event for event in timeline["events"] if event["era_id"] == "helenistico"]
    assert len({event["id"] for event in hellenistic}) == len(hellenistic)
    assert len({event["order"] for event in hellenistic}) == len(hellenistic)
    ordered_ids = [event["id"] for event in hellenistic]
    assert ordered_ids.index("zenon-papyri") < ordered_ids.index("septuagint-torah")
    assert ordered_ids.index("raphia-battle") < ordered_ids.index("seleucid-control-judea")


def test_hellenistic_context_markers_are_not_mistaken_for_biblical_events():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    for event_id in ("zenon-papyri", "tobiad-family-ptolemaic", "raphia-battle"):
        assert events[event_id]["record_type"] == "historical_context"
        assert events[event_id]["ranges"] == []


def test_all_27_new_testament_books_have_individual_composition_markers():
    timeline = get_global_timeline()
    events = [event for event in timeline["events"] if event["id"].startswith("nt-") and event["id"] != "nt-composition-overview"]
    by_id = {event["id"]: event for event in events}
    expected = {
        "nt-matthew", "nt-mark", "nt-luke", "nt-john", "nt-acts",
        "nt-romans", "nt-1cor", "nt-2cor", "nt-galatians", "nt-ephesians",
        "nt-philippians", "nt-colossians", "nt-1thess", "nt-2thess",
        "nt-1timothy", "nt-2timothy", "nt-titus", "nt-philemon",
        "nt-hebrews", "nt-james", "nt-1peter", "nt-2peter", "nt-1john",
        "nt-2john", "nt-3john", "nt-jude", "nt-revelation",
    }
    assert set(by_id) == expected
    assert len(events) == 27
    assert all(event["ranges"] and event["references"] and event["sources"] for event in events)
    assert by_id["nt-1thess"]["year"] == 50
    assert by_id["nt-mark"]["year"] == 68
    assert by_id["nt-matthew"]["year"] == 85
    assert by_id["nt-acts"]["year"] == 85
    assert by_id["nt-revelation"]["year"] == 95
    assert by_id["nt-2peter"]["year"] == 110
    assert "autoria" in by_id["nt-2peter"]["description"]
    assert "autoria paulina" in by_id["nt-1timothy"]["description"]


def test_new_testament_composition_events_highlight_each_book():
    timeline = get_global_timeline("Romanos 8")
    assert "nt-romans" in timeline["highlighted_event_ids"]
    timeline = get_global_timeline("Apocalipse 1")
    assert "nt-revelation" in timeline["highlighted_event_ids"]
    timeline = get_global_timeline("Marcos 1")
    assert "nt-mark" in timeline["highlighted_event_ids"]



def test_early_church_timeline_covers_apostolic_fathers_persecutions_and_imperial_changes():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "clement-corinth-letter", "pliny-trajan-christians",
        "ignatius-letters-martyrdom", "polycarp-martyrdom",
        "justin-martyrdom", "lyons-vienne-persecution",
        "severan-persecution", "decian-persecution",
        "valerian-persecution", "great-persecution",
        "galerius-toleration", "milvian-bridge",
        "edict-milan", "nicaea", "pachomian-monasticism",
        "edict-thessalonica", "constantinople", "jerome-vulgate",
        "sack-of-rome-410", "ephesus", "chalcedon",
        "hagia-sophia-rebuilt", "constantinople-ii",
    }
    assert expected <= set(events)
    assert all(events[event_id]["record_type"] == "historical_context" for event_id in expected - {"edict-milan", "nicaea", "constantinople", "ephesus", "chalcedon"})
    assert all(events[event_id]["ranges"] == [] for event_id in expected)
    assert events["decian-persecution"]["year"] == 250
    assert events["great-persecution"]["year"] == 303
    assert events["edict-thessalonica"]["year"] == 380
    assert events["sack-of-rome-410"]["year"] == 410
    assert events["hagia-sophia-rebuilt"]["year"] == 537
    assert events["constantinople-ii"]["year"] == 553


def test_early_church_events_are_chronologically_ordered_and_disclose_uncertainty():
    timeline = get_global_timeline()
    events = [event for event in timeline["events"] if event["era_id"] == "igreja_antiga"]
    orders = [event["order"] for event in events]
    assert len(orders) == len(set(orders))
    by_id = {event["id"]: event for event in events}
    assert by_id["clement-corinth-letter"]["order"] < by_id["pliny-trajan-christians"]["order"]
    assert by_id["great-persecution"]["order"] < by_id["edict-milan"]["order"]
    assert by_id["edict-milan"]["order"] < by_id["nicaea"]["order"]
    assert by_id["jerome-vulgate"]["order"] < by_id["sack-of-rome-410"]["order"]
    assert by_id["sack-of-rome-410"]["order"] < by_id["ephesus"]["order"]
    assert "discutid" in by_id["ignatius-letters-martyrdom"]["description"]
    assert "não" in by_id["severan-persecution"]["description"]
    assert "não" in by_id["edict-thessalonica"]["description"]



def test_patristic_timeline_includes_eastern_western_and_syrian_figures():
    timeline = get_global_timeline()
    spans = {span["id"]: span for span in timeline["spans"]}
    expected = {
        "irenaeus-lyons", "clement-alexandria", "tertullian",
        "cyprian-carthage", "ephrem-syrian", "eusebius-caesarea",
        "macrina-younger", "basil-caesarea", "gregory-nazianzus",
        "gregory-nyssa", "ambrose-milan", "jerome",
        "john-chrysostom", "cyril-alexandria", "leo-great",
    }
    assert expected <= set(spans)
    assert all(spans[item]["era_id"] == "igreja_antiga" for item in expected)
    assert all(spans[item]["references"] and spans[item]["note"] for item in expected)
    assert spans["ephrem-syrian"]["start_year"] == 306
    assert spans["macrina-younger"]["end_year"] == 379
    assert spans["leo-great"]["end_year"] == 461



def test_jonah_mission_is_explicitly_named_as_the_event_on_the_timeline():
    timeline = get_global_timeline("Jonas 1")
    event = next(item for item in timeline["events"] if item["id"] == "jonah-jeroboam-ii")
    assert event["title"] == "Missão de Jonas a Nínive — contexto do reinado de Jeroboão II"
    assert event["year"] == -780
    assert "não informa o nome do rei contemporâneo nem a data da missão" in event["description"]
    assert "Jonas 1–4" in event["references"]


def test_exile_return_and_apostolic_timeline_fills_missing_biblical_figures():
    timeline = get_global_timeline()
    spans = {item["id"]: item for item in timeline["spans"]}
    expected = {
        "daniel", "hananiah-mishael-azariah", "haggai",
        "zechariah-postexilic", "malachi", "esther", "mordecai",
        "xerxes-i", "artaxerxes-i", "jonathan-maccabeus",
        "simon-maccabeus", "john-hyrcanus", "james-jerusalem",
        "john-apostle", "stephen", "barnabas", "timothy", "luke-evangelist",
    }
    assert expected <= set(spans)
    assert spans["daniel"]["era_id"] == "reinos"
    assert spans["daniel"]["category"] == "prophets"
    assert spans["daniel"]["ranges"] == [["Daniel", 1, 12]]
    assert spans["haggai"]["ranges"] == [["Ageu", 1, 2]]
    assert spans["zechariah-postexilic"]["ranges"] == [["Zacarias", 1, 8]]
    assert spans["malachi"]["precision"] == "approximate_disputed"
    assert spans["john-apostle"]["precision"] == "approximate_disputed"
    assert "não nomeiam seu autor" in spans["luke-evangelist"]["note"]


def test_new_biblical_figures_highlight_their_own_passages():
    assert "daniel" in get_global_timeline("Daniel 6")["highlighted_span_ids"]
    assert "hananiah-mishael-azariah" in get_global_timeline("Daniel 3")["highlighted_span_ids"]
    assert "haggai" in get_global_timeline("Ageu 1")["highlighted_span_ids"]
    assert "esther" in get_global_timeline("Ester 4")["highlighted_span_ids"]
    assert "james-jerusalem" in get_global_timeline("Atos 15")["highlighted_span_ids"]
    assert "timothy" in get_global_timeline("1 Timóteo 1")["highlighted_span_ids"]


def test_missing_minor_prophets_are_present_with_dating_uncertainty_disclosed():
    spans = {item["id"]: item for item in get_global_timeline()["spans"]}
    expected = {"nahum", "habakkuk", "obadiah", "joel", "haggai", "zechariah-postexilic", "malachi"}
    assert expected <= set(spans)
    assert spans["obadiah"]["precision"] == "approximate_disputed"
    assert "há propostas" in spans["obadiah"]["note"].casefold()
    assert spans["joel"]["precision"] == "approximate_disputed"
    assert "pré-exílicas e pós-exílicas" in spans["joel"]["note"]
    assert spans["nahum"]["start_year"] < spans["nahum"]["end_year"]
    assert spans["habakkuk"]["ranges"] == [["Habacuque", 1, 3]]


def test_timeline_version_and_span_identifiers_are_consistent():
    timeline = get_global_timeline()
    ids = [item["id"] for item in timeline["spans"]]
    assert timeline["version"] == "4.0"
    assert len(ids) == len(set(ids))


def test_timeline_adds_major_biblical_and_church_history_events():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "jesus-birth", "jesus-baptism", "jesus-crucifixion-resurrection",
        "paul-conversion", "paul-first-journey", "paul-second-journey",
        "paul-third-journey", "paul-arrest-jerusalem", "didache",
        "marcion-controversy", "muratorian-fragment", "origen-caesarea",
        "nicaea-canon-27-context", "carthage-canon", "gregory-great",
        "islam-emergence", "charlemagne-coronation", "cyril-methodius-mission",
        "anabaptist-beginnings", "english-reformation", "westminster-assembly",
        "first-great-awakening", "carey-modern-missions",
        "british-foreign-bible-society", "world-council-churches",
        "charismatic-renewal", "lausanne-covenant",
    }
    assert expected <= set(events)
    assert events["jesus-birth"]["precision"] == "approximate_disputed"
    assert events["jesus-crucifixion-resurrection"]["precision"] == "approximate_disputed"
    assert events["didache"]["precision"] == "approximate_disputed"
    assert "não" in events["carthage-canon"]["description"]
    assert events["lausanne-covenant"]["year"] == 1974


def test_new_timeline_events_have_unique_orders_and_chronological_sequence():
    timeline = get_global_timeline()
    events = timeline["events"]
    ids = [event["id"] for event in events]
    assert len(ids) == len(set(ids))
    for era_id in {event["era_id"] for event in events}:
        orders = [event["order"] for event in events if event["era_id"] == era_id]
        assert len(orders) == len(set(orders))
    roman = {event["id"]: event for event in events if event["era_id"] == "romano"}
    assert roman["pompey"]["order"] < roman["jesus-birth"]["order"]
    assert roman["jesus-birth"]["order"] < roman["jesus-baptism"]["order"]
    assert roman["jesus-baptism"]["order"] < roman["jesus-crucifixion-resurrection"]["order"]
    assert roman["jesus-crucifixion-resurrection"]["order"] < roman["paul-conversion"]["order"]
    assert roman["paul-first-journey"]["order"] < roman["jerusalem-council"]["order"]
    assert roman["jerusalem-council"]["order"] < roman["paul-second-journey"]["order"]
    assert roman["paul-second-journey"]["order"] < roman["paul-third-journey"]["order"]


def test_new_biblical_events_highlight_the_relevant_passages():
    assert "jesus-baptism" in get_global_timeline("Mateus 3")["highlighted_event_ids"]
    assert "jesus-crucifixion-resurrection" in get_global_timeline("Lucas 24")["highlighted_event_ids"]
    assert "paul-conversion" in get_global_timeline("Atos 9")["highlighted_event_ids"]
    assert "paul-first-journey" in get_global_timeline("Atos 13")["highlighted_event_ids"]
    assert "paul-third-journey" in get_global_timeline("Atos 20")["highlighted_event_ids"]


def test_daniel_narratives_are_individual_timeline_events():
    timeline = get_global_timeline()
    events = {event["id"]: event for event in timeline["events"]}
    expected = {
        "daniel-nebuchadnezzar-dream", "daniel-fall-babylon",
        "daniel-lions-den", "daniel-final-visions",
    }
    assert expected <= set(events)
    assert events["daniel-nebuchadnezzar-dream"]["year"] == -603
    assert events["daniel-fall-babylon"]["year"] == -539
    assert events["daniel-lions-den"]["precision"] == "approximate_disputed"
    assert events["daniel-final-visions"]["ranges"] == [["Daniel", 10, 12]]
    assert "daniel-nebuchadnezzar-dream" in get_global_timeline("Daniel 2")["highlighted_event_ids"]
    assert "daniel-fall-babylon" in get_global_timeline("Daniel 5")["highlighted_event_ids"]
    assert "daniel-lions-den" in get_global_timeline("Daniel 6")["highlighted_event_ids"]


def test_timeline_36_has_unique_event_ids_and_orders():
    timeline = get_global_timeline()
    assert timeline["version"] == "4.0"
    ids = [event["id"] for event in timeline["events"]]
    assert len(ids) == len(set(ids))
    for era_id in {event["era_id"] for event in timeline["events"]}:
        orders = [event["order"] for event in timeline["events"] if event["era_id"] == era_id]
        assert len(orders) == len(set(orders))


def test_study_timeline_gets_short_era_note_not_full_methodology():
    """No estudo vai só a nota curta da época; a metodologia completa
    (dating_note) mora uma vez só na cronologia geral."""
    timeline = get_global_timeline()
    notes = timeline["era_dating_notes"]
    assert {era["id"] for era in timeline["eras"]} == set(notes)
    for era_id, note in notes.items():
        assert 0 < len(note) <= 320, era_id
        assert "Thiele" not in note or era_id == "reinos"
    assert len(timeline["dating_note"]) > 2000
    assert "corregência" in notes["reinos"]
    assert "não se somam" in notes["juizes"]
    assert "aproximadas" in notes["romano"]

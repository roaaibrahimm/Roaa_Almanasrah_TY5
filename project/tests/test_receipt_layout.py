from app.extraction.form_layout import Reading
from app.extraction.receipt_layout import ReceiptRow,branch_from_words,number_reading,parse_rows


def row(text,number="",description=None,latin=""):
    return ReceiptRow(Reading(text,.85),Reading(latin,.8),Reading(number,.75),
                      Reading(text if description is None else description,.9))


def test_receipt_rows_bind_items_and_exclude_subtotal_tax_total():
    result = parse_rows([
        row("Item Amount"),
        row("Archive copy 12.500","12.500","Archive copy"),
        row("Secure envelope 1.750","1.750","Secure envelope"),
        row("Subtotal 14.250","14.250"),
        row("Sales tax 16% 2.280","2.280"),
        row("TOTAL JOD 16.530","16.530"),
    ])
    assert result["items"].value == [
        {"description":"Archive copy","amount":12.5},
        {"description":"Secure envelope","amount":1.75}]
    assert result["tax_amount"].value == 2.28
    assert result["total_amount"].value == 16.53


def test_printed_incorrect_total_is_not_recomputed():
    result = parse_rows([row("Item Amount"),row("Archive copy 12.000","12.000","Archive copy"),
                         row("Subtotal 12.000","12.000"),row("Sales tax 0.000","0.000"),
                         row("TOTAL USD 19.000","19.000")])
    assert result["total_amount"].value == 19


def test_receipt_unknown_values_and_unrecognised_rows_are_not_guessed():
    assert parse_rows([row("Fictional handwritten note 12.500","12.500")]) == {}
    result = parse_rows([row("Payment: unknown"),row("Currency: EUR")])
    assert "currency" not in result and "payment_method" not in result


def test_rtl_headers_and_actual_source_identifiers():
    result = parse_rows([row("طريقة الدفع نقدا"),row("العملة دينار"),
                         row("رقم البوليصة",latin="XYZ987654321J0"),
                         row("التاريخ 09/02/2027"),row("الإجمالي (دينار) 27.500","27.500")])
    assert result["payment_method"].value == "cash"
    assert result["currency"].value == "JOD"
    assert result["waybill_number"].value == "XYZ987654321JO"
    assert result["receipt_date"].value == "2027-02-09"
    assert result["total_amount"].value == 27.5


def test_duplicate_ocr_decimal_marks_only_normalise_punctuation():
    assert number_reading(Reading(".17..250.",.5)) == 17.25
    assert number_reading(Reading("unreadable",.5)) is None


def test_total_disagreement_uses_observed_values_and_reduces_confidence():
    source = row("TOTAL JOD 17.660","17.060",latin="17.060")
    result = parse_rows([source])
    assert result["total_amount"].value == 17.06
    assert result["total_amount"].score < source.latin.score


def test_missing_total_text_does_not_count_numeric_crop_twice():
    source = row("TOTAL JOD","17.060",latin="17.660")
    result = parse_rows([source])
    assert result["total_amount"].value == 17.66
    assert result["total_amount"].score < source.latin.score


def test_branch_word_geometry_excludes_distant_specks_but_keeps_a_real_terminal_letter():
    def word(text, x, width, height=20, conf=90):
        return {"text": text, "left": x, "top": 10, "width": width, "height": height, "conf": conf}
    words = [word("Branch:", 10, 60), word("North", 82, 52), word("Gate", 143, 43),
             word("A", 196, 15), word("i", 340, 3, 5, 70)]
    reading = branch_from_words(words)
    assert reading and reading.value == "North Gate A" and reading.score == .9
    assert branch_from_words([word("Department:", 10, 60), word("North", 82, 52)]) is None


def test_conflicting_printed_branch_headers_are_not_resolved_by_a_directory_guess():
    def row(text, y):
        return [{"text": "Branch:", "left": 10, "top": y, "width": 60, "height": 20, "conf": 90},
                {"text": text, "left": 82, "top": y, "width": 70, "height": 20, "conf": 90}]
    assert branch_from_words(row("North", 10) + row("South", 100)) is None

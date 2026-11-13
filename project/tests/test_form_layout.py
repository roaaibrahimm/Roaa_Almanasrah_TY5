import cv2
import numpy as np
from PIL import Image

from app.config import Settings
from app.extraction.form_layout import checkbox_rows, read_form, selected_option


def test_checkbox_selection_uses_actual_mark_and_rejects_blank():
    image = np.full((100,400), 255, dtype=np.uint8)
    boxes = [(20+80*i,30,30,30) for i in range(4)]
    for x,y,w,h in boxes:
        cv2.rectangle(image,(x,y),(x+w,y+h),0,2)
    assert selected_option(image,boxes,["a","b","c","d"],False).value is None
    cv2.line(image,(106,36),(124,54),0,3)
    cv2.line(image,(124,36),(106,54),0,3)
    assert selected_option(image,boxes,["a","b","c","d"],False).value == "b"
    assert selected_option(image,boxes,["a","b","c","d"],True).value == "c"


def test_unknown_layout_does_not_guess_fields():
    with Image.new("RGB", (400,500), "white") as image:
        assert read_form(image,Settings(),"Unrecognized claim form") == {}

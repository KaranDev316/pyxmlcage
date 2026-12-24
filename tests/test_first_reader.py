"""The ElementTree bridge gives the same text as ElementTree itself."""

import unittest
import xml.etree.ElementTree as ET

from pyxmlcage import XmlCage, parse_safe_xml, to_element_tree


class CommentTests(unittest.TestCase):
    def test_comment_does_not_cut_text(self):
        # A signed name such as this one was read as "admin@a.example" by SAML libraries.
        source = "<r><id>admin@a.example<!-- x -->.evil.example</id><!-- y -->tail<b/><!-- z -->end</r>"
        root = to_element_tree(parse_safe_xml(source))
        self.assertEqual(root.findtext("id"), "admin@a.example.evil.example")
        self.assertEqual(ET.tostring(root), ET.tostring(ET.fromstring(source)))

    def test_processing_instruction_does_not_cut_text(self):
        source = "<r>a<?p d?>b<c/>d<?p d?>e</r>"
        root = to_element_tree(parse_safe_xml(source, allow_processing_instructions=True))
        self.assertEqual(ET.tostring(root), ET.tostring(ET.fromstring(source)))

    def test_comments_are_kept_on_request(self):
        root = to_element_tree(parse_safe_xml("<r>a<!-- x -->b</r>"), include_comments=True)
        self.assertIs(root[0].tag, ET.Comment)
        self.assertEqual((root.text, root[0].tail), ("a", "b"))


class FacadeTests(unittest.TestCase):
    def test_facade_takes_include_comments(self):
        cage = XmlCage()
        document = cage.parse("<r>a<!-- x -->b</r>")
        self.assertEqual(cage.to_element_tree(document).text, "ab")
        self.assertIs(cage.to_element_tree(document, include_comments=True)[0].tag, ET.Comment)


if __name__ == "__main__":
    unittest.main()

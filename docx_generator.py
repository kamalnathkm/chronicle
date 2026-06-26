from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_encyclopedia_docx(data, filename="Naruto_Encyclopedia.docx"):
    print(f"Generating Document: {filename}")
    document = Document()

    # Title
    title = document.add_heading('The Comprehensive Naruto Encyclopedia', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    document.add_paragraph('Generated automatically.')
    document.add_page_break()

    # 1. Characters Section
    document.add_heading('Characters', level=1)
    if 'characters' in data:
        for char in data['characters']:
            document.add_heading(char['name'], level=2)
            p = document.add_paragraph()
            p.add_run("Biography: ").bold = True
            p.add_run(char.get('bio', 'No bio available.'))
    else:
        document.add_paragraph("No characters found.")

    document.add_page_break()

    # 2. Jutsus Section
    document.add_heading('Jutsus (Techniques)', level=1)
    if 'jutsus' in data:
        for jutsu in data['jutsus']:
            document.add_heading(jutsu['name'], level=2)
            p = document.add_paragraph()
            p.add_run("Description: ").bold = True
            p.add_run(jutsu.get('description', 'No description available.'))
    else:
        document.add_paragraph("No jutsus found.")

    document.add_page_break()

    # 3. Arcs Section
    document.add_heading('Story Arcs', level=1)
    if 'arcs' in data:
        for arc in data['arcs']:
            document.add_heading(arc['name'], level=2)
            p = document.add_paragraph()
            p.add_run("Summary: ").bold = True
            p.add_run(arc.get('description', 'No summary available.'))
    else:
        document.add_paragraph("No arcs found.")

    document.add_page_break()

    # 4. Episodes Section
    document.add_heading('Episodes & Transcripts', level=1)
    if 'episodes' in data:
        for ep in data['episodes']:
            document.add_heading(f"Episode {ep['number']}: {ep['title']}", level=2)

            document.add_heading("Transcript / Summary", level=3)
            for line in ep['transcript']:
                document.add_paragraph(line)

            document.add_paragraph("-" * 20)
    else:
        document.add_paragraph("No episodes found.")

    # Save the document
    document.save(filename)
    print(f"Successfully saved to {filename}")

if __name__ == '__main__':
    # Test Data
    test_data = {
        'characters': [{'name': 'Naruto Uzumaki', 'bio': 'The number one hyperactive ninja.'}],
        'jutsus': [{'name': 'Rasengan', 'description': 'A spinning ball of chakra.'}],
        'arcs': [{'name': 'Land of Waves', 'description': 'The first mission.'}],
        'episodes': [{'number': 1, 'title': 'Enter: Naruto Uzumaki!', 'transcript': ['Naruto: I will be Hokage!', 'Iruka: Be quiet!']}]
    }
    create_encyclopedia_docx(test_data, "Test_Encyclopedia.docx")

# Author:   Jared Myers
# Date:     08.07.2025
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal, marshal_with, abort
from flask_cors import CORS

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
api = Api(app)
CORS(app)

MARKS_TYPES_TO_MARKDOWN_CHARS = {
    'em': '*',
    'strong': '**'
}

# API submission of data
class Submit(Resource):
    def parse_content(self, content):
        markdown = ''
        for item in content:
            match item['type']:
                case 'heading':
                    level = item['attrs']['level']
                    heading_content = item['content']
                    for element in heading_content:
                        markdown += f'{"#" * level} {element["text"]}\n'
                    markdown += '\n'
                case 'paragraph':
                    paragraph_content = item['content']
                    for element in paragraph_content:
                        if 'marks' in element.keys():
                            mark_types = [mark['type'] for mark in element['marks']]
                            marks_prefix = ''.join([MARKS_TYPES_TO_MARKDOWN_CHARS[x] for x in mark_types])
                            marks_suffix = marks_prefix[::-1]
                            markdown += f'{marks_prefix}{element["text"]}{marks_suffix}'
                        else:
                            markdown += f'{element["text"]}'
                    markdown += f'\n\n'
                case 'blockquote':
                    if len(item['content']) > 1:
                        for element in item['content']:
                            markdown += f'>{self.parse_content([element]).strip()}\n>\n'
                        markdown += '\n'
                    else:
                        markdown += f'>{self.parse_content(item["content"])}'
                case 'bullet_list':
                    pass
                case 'ordered_list':
                    pass
                case _:
                    pass
        return markdown

    def post(self):
        data = request.get_json()
        markdown = ''
        content = data['content']['content']
        markdown = self.parse_content(content)

        with open('received.md', 'w') as file:
            file.write(markdown)
            file.close()
            print('File Written!')
api.add_resource(Submit, '/api/submit/')

# Main program
if __name__ == '__main__':
    app.run(debug=True)
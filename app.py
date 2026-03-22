from flask import Flask, request
from flask_restx import Api, Resource, fields
import sqlite3

app = Flask(__name__)
api = Api(app, title="Blog API", version="1.0", description="API Blog")

ns = api.namespace('articles', description='Gestion des articles')

def get_db():
    return sqlite3.connect("blog.db")

# Création table
conn = get_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    contenu TEXT NOT NULL,
    auteur TEXT NOT NULL,
    date TEXT,
    categorie TEXT,
    tags TEXT
)
""")
conn.close()

article_model = api.model('Article', {
    'titre': fields.String(required=True),
    'contenu': fields.String(required=True),
    'auteur': fields.String(required=True),
    'date': fields.String,
    'categorie': fields.String,
    'tags': fields.String
})

@ns.route('/')
class ArticleList(Resource):

    @ns.marshal_list_with(article_model)
    def get(self):
        conn = get_db()
        cursor = conn.execute("SELECT * FROM articles")
        data = cursor.fetchall()
        conn.close()
        return [dict(zip([c[0] for c in cursor.description], row)) for row in data]

    @ns.expect(article_model)
    def post(self):
        data = request.json
        conn = get_db()
        cursor = conn.execute("""
        INSERT INTO articles (titre, contenu, auteur, date, categorie, tags)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data['titre'],
            data['contenu'],
            data['auteur'],
            data.get('date'),
            data.get('categorie'),
            data.get('tags')
        ))
        conn.commit()
        conn.close()
        return {"message": "Article créé", "id": cursor.lastrowid}, 201

@ns.route('/<int:id>')
class Article(Resource):

    def get(self, id):
        conn = get_db()
        cursor = conn.execute("SELECT * FROM articles WHERE id=?", (id,))
        article = cursor.fetchone()
        conn.close()

        if not article:
            return {"message": "Non trouvé"}, 404

        return dict(zip([c[0] for c in cursor.description], article))

    def put(self, id):
        data = request.json
        conn = get_db()
        conn.execute("""
        UPDATE articles SET titre=?, contenu=?, categorie=?, tags=? WHERE id=?
        """, (
            data['titre'],
            data['contenu'],
            data.get('categorie'),
            data.get('tags'),
            id
        ))
        conn.commit()
        conn.close()
        return {"message": "Article modifié"}

    def delete(self, id):
        conn = get_db()
        conn.execute("DELETE FROM articles WHERE id=?", (id,))
        conn.commit()
        conn.close()
        return {"message": "Article supprimé"}

@ns.route('/search')
class Search(Resource):

    def get(self):
        query = request.args.get('query')
        conn = get_db()
        cursor = conn.execute("""
        SELECT * FROM articles WHERE titre LIKE ? OR contenu LIKE ?
        """, (f"%{query}%", f"%{query}%"))
        data = cursor.fetchall()
        conn.close()
        return [dict(zip([c[0] for c in cursor.description], row)) for row in data]

if __name__ == '__main__':
    app.run(debug=True)
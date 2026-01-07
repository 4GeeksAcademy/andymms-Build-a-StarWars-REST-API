import os
from flask_admin import Admin
from models import db, User, Character, Planet, Starship, Favorite
from flask_admin.contrib.sqla import ModelView


def user_favorites_formatter(view, context, model, name):
    favs = model.favorites
    if not favs:
        return ""
    results = []
    for f in favs:
        if f.character:
            results.append(f"{f.character.name}")
        if f.planet:
            results.append(f"{f.planet.name}")
        if f.starship:
            results.append(f"{f.starship.name}")
    return ", ".join(results)


def item_fans_formatter(view, context, model, name):
    favs = getattr(model, name)
    if not favs:
        return ""
    return ", ".join([f.user.email for f in favs])


class UserModelView(ModelView):
    column_auto_select_related = True
    column_list = ['id', 'email', 'password', 'is_active', 'favorites']
    column_formatters = {
        'favorites': user_favorites_formatter
    }


class CharacterModelView(ModelView):
    column_auto_select_related = True
    column_list = ['id', 'name', 'height', 'gender', 'favorite_by']
    column_formatters = {
        'favorites': item_fans_formatter
    }


class PlanetModelView(ModelView):
    column_auto_select_related = True
    column_list = ['id', 'name', 'population',
                   'size', 'climate', 'favorite_by']
    column_formatters = {
        'favorites': item_fans_formatter
    }


class StarshipModelView(ModelView):
    column_auto_select_related = True
    column_list = ['id', 'name', 'cost_in_credits', 'speed', 'favorite_by']
    column_formatters = {
        'favorites': item_fans_formatter
    }


class FavoriteModelView(ModelView):
    column_auto_select_related = True
    column_list = ['id', 'user', 'character', 'planet', 'starship']


def setup_admin(app):
    app.secret_key = os.environ.get('FLASK_APP_KEY', 'sample key')
    app.config['FLASK_ADMIN_SWATCH'] = 'cerulean'
    admin = Admin(app, name='4Geeks Admin', template_mode='bootstrap3')

    # Add your models here, for example this is how we add a the User model to the admin
    admin.add_view(UserModelView(User, db.session))
    admin.add_view(CharacterModelView(Character, db.session))
    admin.add_view(PlanetModelView(Planet, db.session))
    admin.add_view(StarshipModelView(Starship, db.session))
    admin.add_view(FavoriteModelView(Favorite, db.session))

    # You can duplicate that line to add mew models
    # admin.add_view(ModelView(YourModelName, db.session))

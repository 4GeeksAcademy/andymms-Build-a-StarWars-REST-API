"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Character, Planet, Starship, Favorite
# from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False
app.json.sort_keys = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints


@app.route('/')
def sitemap():
    return generate_sitemap(app)


@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    users_serialized = []
    for user in users:
        users_serialized.append(user.serialize())
    return jsonify({'data': users_serialized}), 200


@app.route('/people', methods=['GET'])
def get_people():
    characters = Character.query.all()
    characters_serialized = []
    for character in characters:
        characters_serialized.append(character.serialize())
    return jsonify({'data': characters_serialized}), 200


@app.route('/people/<int:people_id>', methods=['GET'])
def get_character(people_id):
    character = Character.query.get(people_id)
    if character is None:
        return jsonify({'msg': 'Character does not exist'}), 404
    character_serialized = character.serialize()
    return jsonify({'data': character_serialized}), 200


@app.route('/planets', methods=['GET'])
def get_planets():
    planets = Planet.query.all()
    planets_serialized = []
    for planet in planets:
        planets_serialized.append(planet.serialize())
    return jsonify({'data': planets_serialized}), 200


@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planet(planet_id):
    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({'msg': 'Planet does not exist'}), 404
    planet_serialized = planet.serialize()
    return jsonify({'data': planet_serialized}), 200


@app.route('/starships', methods=['GET'])
def get_starships():
    starships = Starship.query.all()
    starships_serialized = []
    for starship in starships:
        starships_serialized.append(starship.serialize())
    return jsonify({'data': starships_serialized}), 200


@app.route('/starships/<int:starship_id>', methods=['GET'])
def get_starship(starship_id):
    starship = Starship.query.get(starship_id)
    if starship is None:
        return jsonify({'msg': 'Starship does not exist'}), 404
    starship_serialized = starship.serialize()
    return jsonify({'data': starship_serialized}), 200


@app.route('/character', methods=['POST'])
def add_character():
    body = request.get_json(silent=True)
    if body is None:
        return jsonify({'msg': 'Body is empty'}), 400
    if 'name' not in body:
        return jsonify({'msg': 'Name is required'}), 400
    if 'height' not in body:
        return jsonify({'msg': 'Height is required'}), 400
    if 'gender' not in body:
        return jsonify({'msg': 'Gender must be male, female or droid'}), 400
    new_character = Character()
    new_character.name = body['name']
    new_character.height = body['height']
    new_character.gender = body['gender'].lower()
    db.session.add(new_character)
    db.session.commit()
    return jsonify({'msg': 'Character added successfully'}), 201


@app.route('/planet', methods=['POST'])
def add_planet():
    body = request.get_json(silent=True)
    if body is None:
        return jsonify({'msg': 'Body is empty'}), 400
    if 'name' not in body:
        return jsonify({'msg': 'Name is required'}), 400
    if 'population' not in body:
        return jsonify({'msg': 'Population is required'}), 400
    if 'size' not in body:
        return jsonify({'msg': 'Size is required'}), 400
    if 'climate' not in body:
        return jsonify({'msg': 'Climate is required'}), 400
    new_planet = Planet()
    new_planet.name = body['name']
    new_planet.population = body['population']
    new_planet.size = body['size']
    new_planet.climate = body['climate']
    db.session.add(new_planet)
    db.session.commit()
    return jsonify({'msg': 'Planet added successfully'}), 201


@app.route('/starship', methods=['POST'])
def add_starship():
    body = request.get_json(silent=True)
    if body is None:
        return jsonify({'msg': 'Body is empty'}), 400
    if 'name' not in body:
        return jsonify({'msg': 'Name is required'}), 400
    if 'cost_in_credits' not in body:
        return jsonify({'msg': 'Cost in credits is required'}), 400
    if 'speed' not in body:
        return jsonify({'msg': 'Speed is required'}), 400
    new_starship = Starship()
    new_starship.name = body['name']
    new_starship.cost_in_credits = body['cost_in_credits']
    new_starship.speed = body['speed']
    db.session.add(new_starship)
    db.session.commit()
    return jsonify({'msg': 'Starship added successfully'}), 201


@app.route('/favorite/people/<int:people_id>/user/<int:user_id>', methods=['POST'])
def add_favorite_character(people_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg': f'User with id {user_id} does not exist'}), 404

    character = Character.query.get(people_id)
    if character is None:
        return jsonify({'msg': f'Character with id {people_id} does not exist'}), 404

    existing_favorite = Favorite.query.filter_by(
        user_id=user_id, character_id=people_id).first()
    if existing_favorite:
        return jsonify({'msg': 'This character is already in your favorites'}), 400

    new_favorite = Favorite()
    new_favorite.user_id = user_id
    new_favorite.character_id = people_id
    db.session.add(new_favorite)
    db.session.commit()
    return jsonify({'msg': 'Favorite character added successfully'}), 201


@app.route('/favorite/planet/<int:planet_id>/user/<int:user_id>', methods=['POST'])
def add_favorite_planet(planet_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg': f'User with id {user_id} does not exist'}), 404

    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({'msg': f'Planet with id {planet_id} does not exist'}), 404

    existing_favorite = Favorite.query.filter_by(
        user_id=user_id, planet_id=planet_id).first()
    if existing_favorite:
        return jsonify({'msg': 'This planet is already in your favorites'}), 400

    new_favorite = Favorite()
    new_favorite.user_id = user_id
    new_favorite.planet_id = planet_id
    db.session.add(new_favorite)
    db.session.commit()
    return jsonify({'msg': 'Favorite planet added successfully'}), 201


@app.route('/favorite/starship/<int:starship_id>/user/<int:user_id>', methods=['POST'])
def add_favorite_starship(starship_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg': f'User with id {user_id} does not exist'}), 404

    starship = Starship.query.get(starship_id)
    if starship is None:
        return jsonify({'msg': f'Starship with id {starship_id} does not exist'}), 404

    existing_favorite = Favorite.query.filter_by(
        user_id=user_id, starship_id=starship_id).first()
    if existing_favorite:
        return jsonify({'msg': 'This Starship is already in your favorites'}), 400

    new_favorite = Favorite()
    new_favorite.user_id = user_id
    new_favorite.starship_id = starship_id
    db.session.add(new_favorite)
    db.session.commit()
    return jsonify({'msg': 'Favorite starship added successfully'}), 201


@app.route('/favorite/people/<int:people_id>/user/<int:user_id>', methods=['DELETE'])
def remove_favorite_character(people_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg': f'User with id {user_id} does not exist'}), 404

    character = Character.query.get(people_id)
    if character is None:
        return jsonify({'msg': f'Character with id {people_id} does not exist'}), 404

    existing_favorite = Favorite.query.filter_by(
        user_id=user_id, character_id=people_id).first()
    if existing_favorite is None:
        return jsonify({'msg': 'This character is not in your favorites'}), 400

    db.session.delete(existing_favorite)
    db.session.commit()
    return jsonify({'msg': 'Favorite character removed successfully'}), 201


@app.route('/favorite/planet/<int:planet_id>/user/<int:user_id>', methods=['DELETE'])
def remove_favorite_planet(planet_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg': f'User with id {user_id} does not exist'}), 404

    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({'msg': f'Planet with id {planet_id} does not exist'}), 404

    existing_favorite = Favorite.query.filter_by(
        user_id=user_id, planet_id=planet_id).first()
    if existing_favorite is None:
        return jsonify({'msg': 'This planet is not in your favorites'}), 400

    db.session.delete(existing_favorite)
    db.session.commit()
    return jsonify({'msg': 'Favorite planet removed successfully'}), 201


@app.route('/favorite/starship/<int:starship_id>/user/<int:user_id>', methods=['DELETE'])
def remove_favorite_starship(starship_id, user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg': f'User with id {user_id} does not exist'}), 404

    starship = Starship.query.get(starship_id)
    if starship is None:
        return jsonify({'msg': f'Starship with id {starship_id} does not exist'}), 404

    existing_favorite = Favorite.query.filter_by(
        user_id=user_id, starship_id=starship_id).first()
    if existing_favorite is None:
        return jsonify({'msg': 'This starship is not in your favorites'}), 400

    db.session.delete(existing_favorite)
    db.session.commit()
    return jsonify({'msg': 'Favorite starship removed successfully'}), 201


@app.route('/character/<int:people_id>', methods=['PUT'])
def update_character(people_id):
    request_body = request.get_json(silent=True)
    if request_body is None:
        return jsonify({'msg': 'Body is empty'}), 400

    character = Character.query.get(people_id)
    if character is None:
        return jsonify({'msg': 'Character does not exist'}), 404
    if 'name' in request_body:
        character.name = request_body['name']
    if 'height' in request_body:
        character.height = request_body['height']
    if 'gender' in request_body:
        character.gender = request_body['gender'].lower()
    db.session.commit()
    return jsonify({'msg': 'Character updated successfully', 'data': character.serialize()}), 201


@app.route('/planet/<int:planet_id>', methods=['PUT'])
def update_planet(planet_id):
    request_body = request.get_json(silent=True)
    if request_body is None:
        return jsonify({'msg': 'Body is empty'}), 400

    planet = Planet.query.get(planet_id)
    if planet is None:
        return jsonify({'msg': 'Planet does not exist'}), 404
    if 'name' in request_body:
        planet.name = request_body['name']
    if 'population' in request_body:
        planet.population = request_body['population']
    if 'size' in request_body:
        planet.size = request_body['size']
    if 'climate' in request_body:
        planet.climate = request_body['climate']
    db.session.commit()
    return jsonify({'msg': 'Planet updated successfully', 'data': planet.serialize()}), 201


@app.route('/starship/<int:starship_id>', methods=['PUT'])
def update_starship(starship_id):
    request_body = request.get_json(silent=True)
    if request_body is None:
        return jsonify({'msg': 'Body is empty'}), 400

    starship = Starship.query.get(starship_id)
    if starship is None:
        return jsonify({'msg': 'Starship does not exist'}), 404
    if 'name' in request_body:
        starship.name = request_body['name']
    if 'cost_in_credits' in request_body:
        starship.cost_in_credits = request_body['cost_in_credits']
    if 'speed' in request_body:
        starship.speed = request_body['speed']
    db.session.commit()
    return jsonify({'msg': 'Starship updated successfully', 'data': starship.serialize()}), 201


@app.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    request_body = request.get_json(silent=True)
    if request_body is None:
        return jsonify({'msg': 'Body is empty'}), 400

    user = User.query.get(user_id)
    if user is None:
        return jsonify({'msg': 'User does not exist'}), 404
    if 'email' in request_body:
        user.email = request_body['email']
    if 'password' in request_body:
        user.password = request_body['password']
    db.session.commit()
    return jsonify({'msg': 'User updated successfully', 'data': user.serialize()}), 201


# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)

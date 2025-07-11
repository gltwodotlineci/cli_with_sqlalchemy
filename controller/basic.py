from authenification import authenticate, permission, permission_create_user
from models import User


class BasicPilot:
    def __init__(self, controll_classe_name, session):
        self.controll_classe_name = controll_classe_name
        self.session = session

    def create_obj(self, perm_list):
        usr_dict = authenticate()
        if usr_dict is None:
            return None, "No authentication"

        request_usr = self.session.query(User).filter_by(
            id=usr_dict.get("id")).first()
        perm, user = permission(perm_list, request_usr)
        if perm is False:
            return None, "No permission"
        return user, ""

    def all_obj(self):
        return self.controll_classe_name(self.session).all()

    def get_obj(self, key, field):
        return self.controll_classe_name(self.session).get(key, field)

    def update_obj(self, key, field, field_name, val):
        usr_dict = authenticate()
        if usr_dict is None:
            return None, "no authentication"

        cl = self.controll_classe_name(self.session).get(key, field)
        data = cl.__dict__
        data[field_name] = val
        self.controll_classe_name(self.session).update(key, field, data)
        cl = self.controll_classe_name(self.session).get(key, field)
        return True, ""

    def delete_obj(self, key, key_val, perm_list):
        usr_dict = authenticate()
        if usr_dict is None:
            return None, "no authentication"
        request_usr = self.session.query(User).filter_by(
            id=usr_dict.get("id")).first()
        perm, _ = permission(perm_list, request_usr)
        if perm is False:
            return None, "not the permission"

        return self.controll_classe_name(self.session).delete(key, key_val)

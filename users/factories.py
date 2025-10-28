from .models import Usuario, EstudiantePerfil, ColaboradorPerfil, PsicologoPerfil

class UserCreator:
    @staticmethod
    def create_user(tipo, username, password, email):
        # Usar create() en lugar de create_user() ya que Usuario es un AbstractUser
        user = Usuario.objects.create(
            username=username,
            email=email,
            tipo_usuario=tipo
        )
        user.set_password(password)  # Importante: encriptar la contraseña
        user.save()
        return user

class StudentCreator:
    @staticmethod
    def create_user(username, password, email, career, semester):
        # Crear usuario primero
        user = Usuario.objects.create(
            username=username,
            email=email,
            tipo_usuario='estudiante'
        )
        user.set_password(password)  # Encriptar contraseña
        user.save()
        
        # Luego crear el perfil
        EstudiantePerfil.objects.create(user=user, career=career, semester=semester)
        return user

class CollaboratorCreator:
    @staticmethod
    def create_user(username, password, email, attribute):
        user = Usuario.objects.create(
            username=username,
            email=email,
            tipo_usuario='colaborador'
        )
        user.set_password(password)  # Encriptar contraseña
        user.save()
        
        ColaboradorPerfil.objects.create(user=user, attribute=attribute)
        return user

class PsicologoCreator:
    @staticmethod
    def create_user(username, password, email, attribute):
        user = Usuario.objects.create(
            username=username,
            email=email,
            tipo_usuario='psicologo'
        )
        user.set_password(password)  # Encriptar contraseña
        user.save()
        
        PsicologoPerfil.objects.create(user=user, attribute=attribute)
        return user
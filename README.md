Se requiere tener una cuenta y crear una integración de Checkout pro: https://www.mercadopago.com.co/developers/es/docs#online-payments

En el entorno virtual del proyecto instalar lo siguiente:

En el caso de Mac:  
python3 -m venv venv

source venv/bin/activate

pip install django

python3 -m pip install mercadopago

python -m pip install python-dotenv

Hacer migraciones:

python3 manage.py makemigrations

python3 manage.py migrate

Crear un superuser para ingresar a través de esa interfaz los producto:

python3 manage.py createsuperuser
seguir el paso a paso.

Crear archivo en la carpeta donde esta el mánage.py el .env.

.env 
MP_ACCESS_TOKEN=mi token de la integración de mercado pago.

Para generar la simulación de pago, la url seria: 
127.0.0.1/8000/carrito/agregar/<int:producto_id>

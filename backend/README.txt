Django MongoDB Backend - Project Template

This is a Django project starter template for the Django MongoDB Backend.
In order to use it with your version of Django:

- Find your Django version. From the command line:

django-admin --version
>> 6.0

CREATE THE DJANGO PROJECT

From your shell, run the following command to create a new Django project,
replacing the {{ project_name }} and {{ version }} sections:

django-admin startproject {{ project_name }} --template https://github.com/mongodb-labs/django-mongodb-project/archive/refs/heads/{{ version }}.x.zip

For a project named example using django==6.0.*, the command is:

django-admin startproject example --template https://github.com/mongodb-labs/django-mongodb-project/archive/refs/heads/6.0.x.zip

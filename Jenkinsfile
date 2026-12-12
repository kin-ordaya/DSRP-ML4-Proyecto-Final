pipeline {
    agent any

    environment {
        REGISTRY = "docker.io/tu_usuario"
        IMAGE_NAME = "dsrp-ml4-proyecto-final"
        DOCKER_HUB_CREDENTIALS = "docker-hub-creds"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Instalar dependencias') {
            steps {
                sh 'uv pip install -r requirements.txt'
            }
        }

        stage('Ejecutar pruebas') {
            steps {
                sh 'uv run pytest tests/ -v'
            }
        }

        stage('Build imagen Docker') {
            steps {
                sh 'docker build -t ${REGISTRY}/${IMAGE_NAME}:latest .'
            }
        }

        stage('Login Docker Hub') {
            steps {
                sh 'docker login -u ${DOCKER_HUB_USER} -p ${DOCKER_HUB_PASSWORD}'
            }
        }

        stage('Push imagen Docker') {
            steps {
                sh 'docker push ${REGISTRY}/${IMAGE_NAME}:latest'
            }
        }

        stage('Desplegar') {
            steps {
                echo 'Despliegue listo en Render (se gestiona desde Docker Hub)'
            }
        }
    }

    post {
        always {
            cleanWorkspace()
        }
    }
}

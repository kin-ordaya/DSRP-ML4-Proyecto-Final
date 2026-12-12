pipeline {
    agent any

    environment {
        REGISTRY = "docker.io/aokifree"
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

        stage('Login y Push a Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: "${DOCKER_HUB_CREDENTIALS}",
                        usernameVariable: 'DOCKER_HUB_USER',
                        passwordVariable: 'DOCKER_HUB_PASSWORD'
                    )
                ]) {
                    sh 'echo "$DOCKER_HUB_PASSWORD" | docker login -u "$DOCKER_HUB_USER" --password-stdin'
                    sh 'docker push ${REGISTRY}/${IMAGE_NAME}:latest'
                }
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


pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'jayuttam/career_ai'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                echo 'GitHub checkout successful'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv backend/.venv-ci

                    backend/.venv-ci/bin/pip install --upgrade pip

                    backend/.venv-ci/bin/pip install \
                        -r backend/requirements.txt

                    backend/.venv-ci/bin/pip install pytest httpx
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    if find backend/tests -type f \
                        \\( -name 'test_*.py' -o -name '*_test.py' \\) \
                        -print -quit | grep -q .; then

                        PYTHONPATH=backend backend/.venv-ci/bin/python \
                            -m pytest backend/tests -v
                    else
                        echo "No Python test files found; skipping."
                    fi
                '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build \
                        -t ${DOCKER_IMAGE}:${BUILD_NUMBER} \
                        -t ${DOCKER_IMAGE}:latest .
                '''
            }
        }

        stage('Verify Docker Image') {
            steps {
                sh '''
                    docker image inspect ${DOCKER_IMAGE}:${BUILD_NUMBER}
                    echo "Docker image built successfully!"
                '''
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKERHUB_USERNAME',
                    passwordVariable: 'DOCKERHUB_PASSWORD'
                )]) {
                    sh '''
                        set +x

                        echo "$DOCKERHUB_PASSWORD" | docker login \
                            -u "$DOCKERHUB_USERNAME" \
                            --password-stdin

                        docker push ${DOCKER_IMAGE}:${BUILD_NUMBER}

                        docker push ${DOCKER_IMAGE}:latest

                        docker logout
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'CareerAI CI/CD pipeline completed successfully!'
            echo 'Docker images pushed to Docker Hub.'
        }

        failure {
            echo 'Pipeline failed. Check Console Output.'
        }

        always {
            echo 'Pipeline execution finished.'
        }
    }
}

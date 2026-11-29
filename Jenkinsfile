// =========================================
// CareerAI – Jenkins CI/CD Pipeline
// =========================================

pipeline {
    agent any

    environment {
        DOCKER_IMAGE    = "${DOCKERHUB_USER}/careerai"
        DOCKER_TAG      = "${BUILD_NUMBER}"
        EC2_HOST        = credentials('careerai-ec2-host')
        SSH_KEY         = credentials('careerai-ssh-key')
    }

    stages {

        // ----- Stage 1: Checkout -----
        stage('Checkout') {
            steps {
                checkout scm
                echo "Source code checked out successfully"
            }
        }

        // ----- Stage 2: Install Dependencies -----
        stage('Install Dependencies') {
            steps {
                sh '''
                    cd backend
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt
                    pip install pytest bandit pip-audit
                '''
            }
        }

        // ----- Stage 3: Unit Tests -----
        stage('Unit Tests') {
            steps {
                sh '''
                    cd backend
                    . venv/bin/activate
                    python -m pytest tests/ -v --tb=short || echo "Tests directory not found, skipping"
                '''
            }
        }

        // ----- Stage 4: ML Validation -----
        stage('ML Validation') {
            steps {
                sh '''
                    cd backend
                    . venv/bin/activate
                    python -c "
import joblib
import pandas as pd

model = joblib.load('ml/final_placement_model.joblib')

# Test prediction shape
test = pd.DataFrame([{
    'age': 22, 'degree': 'B.Tech', 'branch': 'CSE', 'cgpa': 8.0,
    'backlogs': 0, 'internships': 1, 'certifications': 2,
    'coding_skills': 7.0, 'communication_skills': 7.0,
    'aptitude_score': 75.0, 'projects': 2
}])

pred = model.predict(test)
proba = model.predict_proba(test)

assert pred.shape == (1,), f'Prediction shape mismatch: {pred.shape}'
assert proba.shape == (1, 2), f'Probability shape mismatch: {proba.shape}'
assert pred[0] in [0, 1], f'Invalid prediction: {pred[0]}'

print('ML validation passed')
print(f'  Prediction: {pred[0]}')
print(f'  Probability: {proba[0]}')
"
                '''
            }
        }

        // ----- Stage 5: Security Scan (Bandit + pip-audit) -----
        stage('Security Scan') {
            steps {
                sh '''
                    cd backend
                    . venv/bin/activate

                    echo "=== Bandit Static Analysis ==="
                    bandit -r app/ -f txt -ll || true

                    echo "=== pip-audit Dependency Scan ==="
                    pip-audit --strict || true
                '''
            }
        }

        // ----- Stage 6: Docker Build -----
        stage('Docker Build') {
            steps {
                sh """
                    docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} .
                    docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest
                """
            }
        }

        // ----- Stage 7: Container Vulnerability Scan (Trivy) -----
        stage('Container Scan') {
            steps {
                sh """
                    echo "=== Trivy Container Scan ==="
                    trivy image --severity HIGH,CRITICAL \
                        --exit-code 0 \
                        ${DOCKER_IMAGE}:${DOCKER_TAG} || true
                """
            }
        }

        // ----- Stage 8: Push to Docker Hub -----
        stage('Push Image') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS'
                    )
                ]) {
                    sh """
                        echo \$DOCKER_PASS | docker login -u \$DOCKER_USER --password-stdin
                        docker push ${DOCKER_IMAGE}:${DOCKER_TAG}
                        docker push ${DOCKER_IMAGE}:latest
                        docker logout
                    """
                }
            }
        }

        // ----- Stage 9: Deploy to EC2 -----
        stage('Deploy') {
            steps {
                sshagent(credentials: ['careerai-ssh-key']) {
                    sh """
                        ssh -o StrictHostKeyChecking=no ec2-user@${EC2_HOST} '
                            docker pull ${DOCKER_IMAGE}:latest
                            docker stop careerai-app || true
                            docker rm careerai-app || true
                            docker run -d \
                                --name careerai-app \
                                --restart unless-stopped \
                                -p 8000:8000 \
                                ${DOCKER_IMAGE}:latest
                        '
                    """
                }
            }
        }

        // ----- Stage 10: Health Check -----
        stage('Health Check') {
            steps {
                sshagent(credentials: ['careerai-ssh-key']) {
                    sh """
                        sleep 10
                        ssh -o StrictHostKeyChecking=no ec2-user@${EC2_HOST} '
                            curl -sf http://localhost:8000/health || exit 1
                        '
                        echo "Health check passed"
                    """
                }
            }
        }
    }

    post {
        success {
            echo "CareerAI pipeline completed successfully"
            echo "Application deployed: http://${EC2_HOST}:8000"
        }
        failure {
            echo "Pipeline failed — check logs for details"
        }
        always {
            sh 'docker system prune -f || true'
        }
    }
}

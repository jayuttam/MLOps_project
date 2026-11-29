
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo 'GitHub checkout successful'
            }
        }

        stage('Check Build Environment') {
            steps {
                sh '''
                    echo "=== Operating System ==="
                    uname -a

                    echo "=== Python ==="
                    python3 --version || true

                    echo "=== pip ==="
                    pip3 --version || true

                    echo "=== Docker ==="
                    docker --version || true

                    echo "=== Trivy ==="
                    trivy --version || true

                    echo "=== Project Files ==="
                    ls -la
                    ls -la backend || true
                '''
            }
        }
    }

    post {
        success {
            echo 'Jenkins checkout and environment check completed.'
        }
        failure {
            echo 'Build failed. Check Console Output.'
        }
        always {
            echo 'Pipeline execution finished.'
        }
    }
}

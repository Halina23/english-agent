pipeline {
    agent any

    environment {
        ANTHROPIC_API_KEY = credentials('anthropic-api-key')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Lint Backend') {
            steps {
                dir('backend') {
                    sh 'pip install flake8 --quiet'
                    sh 'flake8 . --max-line-length=120 --exclude=__pycache__ || true'
                }
            }
        }

        stage('Build Frontend') {
            steps {
                dir('frontend') {
                    sh 'npm install'
                    sh 'npm run build'
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t english-agent-backend ./backend'
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    docker run -d --name test-backend \
                        -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY \
                        -p 8001:8000 english-agent-backend
                    sleep 5
                    curl -f http://localhost:8001/health || exit 1
                    docker stop test-backend
                    docker rm test-backend
                '''
            }
        }
    }

    post {
        always {
            sh 'docker rm -f test-backend || true'
        }
        success {
            echo 'Build passed! English Agent is ready.'
        }
        failure {
            echo 'Build failed. Check the logs.'
        }
    }
}

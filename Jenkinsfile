pipeline {
    agent any
    options { timeout(time: 20, unit: 'MINUTES') }
    stages {
        stage('Verify') {
            steps { sh 'sh scripts/ci-check.sh' }
        }
    }
}

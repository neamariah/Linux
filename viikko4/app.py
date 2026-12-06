import os
import pymysql
from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    connection = pymysql.connect(
        unix_socket="/run/mysqld/mysqld.sock",
        user="viikko4_read",
        password=os.environ["DB_PASSWORD"],
        database="viikko2",
        cursorclass=pymysql.cursors.DictCursor
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS kaynnit FROM visits")
            result = cursor.fetchone()
            kaynnit = result["kaynnit"]
    finally:
        connection.close()

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Week 4 - Backup and Database Replication</title>

        <style>
            body {{
                font-family: system-ui, sans-serif;
                max-width: 900px;
                margin: 40px auto;
                padding: 0 20px;
                background: #f1f5f9;
                color: #172033;
                line-height: 1.6;
            }}

            h1, h2 {{
                color: #286b68;
            }}

            section {{
                background: white;
                padding: 20px;
                margin: 20px 0;
                border-radius: 12px;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 12px;
            }}

            th, td {{
                border: 1px solid #cbd5e1;
                padding: 10px;
                text-align: left;
            }}

            th {{
                background: #dbeafe;
            }}

            code {{
                background: #e2e8f0;
                padding: 2px 5px;
                border-radius: 4px;
            }}

            a {{
                color: #1746a2;
            }}

            .notice {{
                background: #eaf2f1;
                padding: 12px;
                border-radius: 8px;
            }}
        </style>
    </head>

    <body>
        <h1>Week 4 - Server Cloning, Backups and Database Replication</h1>

        <section>
            <h2>Server environment</h2>

            <table>
                <tr>
                    <th>Server</th>
                    <th>Role</th>
                    <th>Address</th>
                </tr>
                <tr>
                    <td>Flinux</td>
                    <td>Original server and MariaDB primary</td>
                    <td>86.50.21.201</td>
                </tr>
                <tr>
                    <td>Flinux2</td>
                    <td>Backup server and MariaDB replica</td>
                    <td>86.50.23.122</td>
                </tr>
            </table>

            <p>
                Both of these servers run Ubuntu 26.04.1 LTS.
                I created Flinux2 from a snapshot of the original server.
            </p>
        </section>

        <section>
            <h2>Website links</h2>

            <ul>
                <li>
                    <a href="http://86.50.21.201/viikko2/">
                        Week 2 
                    </a>
                </li>
                <li>
                    <a href="http://86.50.21.201/viikko3/">
                        Week 3 
                    </a>
                </li>
                <li>
                    <a href="http://86.50.23.122/viikko4/">
                        Week 4 
                    </a>
                </li>
            </ul>
        </section>

        <section>
            <h2>Database replication</h2>

            <p>
                MariaDB replication copies database changes from
                the primary server Flinux to the replica server Flinux2.
            </p>

            <ul>
                <li>Primary server ID: 1</li>
                <li>Replica server ID: 2</li>
                <li>Replication user: <code>replica</code></li>
                <li>Replica database: <code>viikko2</code></li>
            </ul>

            <p>
                The replica server is configured with
                <code>read_only=ON</code>.
                The application uses the database account
                <code>viikko4_read</code>, which has SELECT permission
                only on the visits table.
            </p>

            <h2>Visitor counter on the replica</h2>

            <p>
                <strong>{kaynnit}</strong> visits.
            </p>
        </section>

        <section>
            <h2>Automated website backups</h2>

            <p>
                Flinux2 downloads the original server's website files
                from Flinux using rsync over SSH.
            </p>

            <ul>
                <li>Source: <code>/var/www/html/</code> on Flinux</li>
                <li>Backup location: <code>/var/backups/www/</code> on Flinux2</li>
                <li>Backup script: <code>/usr/local/sbin/backup-www.sh</code></li>
                <li>Schedule: every hour, at minute 0</li>
                <li>Log file: <code>/var/log/www-backup.log</code></li>
            </ul>

            <p>
                Each backup is stored with a timestamp. This saves multiple versions
                of the website files.
            </p>

            <p>
                The cron job uses <code>flock</code> to prevent
                overlapping backup processes.
            </p>
        </section>

        <section>
            <h2>Users, ownership and permissions</h2>

            <table>
                <tr>
                    <th>Resource</th>
                    <th>Owner / permissions</th>
                    <th>Purpose</th>
                </tr>
                <tr>
                    <td>Backup directory</td>
                    <td>root:root, 755</td>
                    <td>Stores website backups</td>
                </tr>
                <tr>
                    <td>Backup script</td>
                    <td>root:root, 750</td>
                    <td>Runs the backup process</td>
                </tr>
                <tr>
                    <td>Environment file</td>
                    <td>root:ubuntu, 640</td>
                    <td>Stores the application's database password</td>
                </tr>
                <tr>
                    <td>Database account</td>
                    <td>viikko4_read</td>
                    <td>Read-only access to the visits table</td>
                </tr>
            </table>

            <p>
                The backup process runs as root through cron.
                The Flask application runs as the ubuntu user.
                
            </p>
        </section>

        <section>
            <h2>Commands and tools used</h2>

            <ul>
                <li><code>rsync</code> - copies website files between servers</li>
                <li><code>ssh</code> - provides a secure connection for backups</li>
                <li><code>cron</code> - schedules automatic backups</li>
                <li><code>flock</code> - prevents overlapping backup jobs</li>
                <li><code>MariaDB</code> - database replication</li>
                <li><code>systemctl</code> - manages background services</li>
                <li><code>nginx</code> - serves the web application</li>
                <li><code>Gunicorn</code> - runs the Flask application</li>
            </ul>
        </section>

        <section>
            <h2>Test results</h2>

            <table>
                <tr>
                    <th>Test</th>
                    <th>Result</th>
                </tr>
                <tr>
                    <td>Week 2 page on the original server</td>
                    <td>Passed</td>
                </tr>
                <tr>
                    <td>Week 4 page on the replica server</td>
                    <td>Passed</td>
                </tr>
                <tr>
                    <td>MariaDB replication after reboot</td>
                    <td>Passed - both threads running, 0 seconds behind</td>
                </tr>
                <tr>
                    <td>Visitor count matches between servers</td>
                    <td>Passed</td>
                </tr>
                <tr>
                    <td>Replica page does not modify the database</td>
                    <td>Passed</td>
                </tr>
                <tr>
                    <td>Three automatic website backups</td>
                    <td>Passed</td>
                </tr>
                <tr>
                    <td>Restored file compared with backup copy</td>
                    <td>Passed</td>
                </tr>
                <tr>
                    <td>Nginx, MariaDB, cron and application after reboot</td>
                    <td>Passed</td>
                </tr>
                <tr>
                    <td>Automatic backup after reboot</td>
                    <td>Passed</td>
                </tr>
            </table>

            <h2>Automatic backup runs</h2>

            <ul>
                <li>2026-11-19 12:00 UTC:
                    /var/backups/www/20261119-120001</li>
                <li>2026-11-19 13:00 UTC:
                    /var/backups/www/20261119-130001</li>
                <li>2026-11-19 14:00 UTC:
                    /var/backups/www/20261119-140002
                    (after reboot)</li>
            </ul>

            <p>
                All three of the backups run successfully.
                A file was restored from a backup directory to a
                separate test location and compared with the
                backed-up file using cmp. The files were identical.
            </p>

            <p>
                After rebooting Flinux2, services started automatically. 
		MariaDB replication resumed successfully after reboot and the next scheduled website backup
                completed successfully.
            </p>
        </section>
            <h2>What I learned: </h2>
	<p>
	This weekly assignment was overall pretty hard for me. It was hard to understand and learn what does what. I still do need to study this topic more to completely understand everything, so I'd say this whole assignment was my learning point.
	</p>
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run()


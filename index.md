---
layout: default
title: "Home"
---
<!-- 
TODO: Add search function
TODO: Add instrument pages and links
TODO: Add filter function
TODO: Don't show all of the categories 
TODO: Make category titles smaller
See also doc for more features
-->
# Studiensammlung Musikinstrumente & Medien
Willkommen in der Datenbank der Studiensammlung Musikinstrumente & Medien der JMU Würzburg. 

<div class="table">
  <table>
  <thead>
    <tr>
      <!-- Take column names from first entry -->
      {% for column in site.data.instruments.first %}
      <th>{{ column[0] | escape }}</th>
      {% endfor %}
    </tr>
  </thead>
  <tbody>
    {% for row in site.data.instruments %}
    <tr>
      {% for column in row %}
      <td>{{ column[1] | escape }}</td>
      {% endfor %}
    </tr>
    {% endfor %}
  </tbody>
</table>
</div>

---
layout: default
title: "Home"
---
<!-- 
TODO: Add search function
TODO: Add instrument pages and links (probably only works once we have all the instruments)
TODO: Add filter function
TODO: Make category titles smaller
TODO: decide categories to show
See also doc for more features
-->
# Studiensammlung Musikinstrumente & Medien
Willkommen in der Datenbank der Studiensammlung Musikinstrumente & Medien der JMU Würzburg. 

<div class="table">
  {% assign categories="object title,object type,material,century,geographical information - country" | split: "," %}
  
  <table>
  <thead>
    <tr>
      <!-- Take column names from categories -->
      {% for column in categories %}
      <th>{{ column | escape }}</th>
      {% endfor %}
    </tr>
  </thead>
  <tbody>
    {% for row in site.data.instruments %}
    <tr>
      {% for column in categories %}
      <td>{{ row[column] | escape }}</td>
      {% endfor %}
    </tr>
    {% endfor %}
  </tbody>
</table>
</div>
